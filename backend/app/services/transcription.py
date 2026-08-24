import os
import re
import io
import wave
import threading
from typing import List, Dict, Any, Tuple, Optional
import numpy as np
from pypdf import PdfReader
import docx
from ..config import settings

try:
    import mutagen
    from mutagen.mp3 import MP3
    from mutagen.mp4 import MP4
    from mutagen.wave import WAVE
except ImportError:
    mutagen = None

try:
    import whisper
except ImportError:
    whisper = None

try:
    import speech_recognition as sr
except ImportError:
    sr = None

try:
    import av
except ImportError:
    av = None

_whisper_lock = threading.Lock()
_whisper_model = None
_loaded_model_name = None

def get_whisper_model(model_name: Optional[str] = None):
    """
    Thread-safely initializes and caches the Whisper speech-to-text model on CPU.
    Guarantees that concurrent requests do not spawn redundant duplicate model instances.
    """
    global _whisper_model, _loaded_model_name
    if whisper is None:
        return None
    
    target_model = model_name or settings.WHISPER_MODEL or "tiny"
    device = settings.WHISPER_DEVICE or "cpu"
    
    with _whisper_lock:
        if _whisper_model is None or _loaded_model_name != target_model:
            try:
                _whisper_model = whisper.load_model(target_model, device=device)
                _loaded_model_name = target_model
            except Exception as e:
                raise AudioProcessingError(f"Failed to load Whisper model '{target_model}' on {device}: {e}")
    return _whisper_model

class AudioProcessingError(Exception):
    """Raised when audio ingestion or speech-to-text fails with a specific diagnostic message."""
    pass

def format_seconds(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hrs:02d}:{mins:02d}:{secs:02d}"

def parse_time_str(time_str: str) -> float:
    parts = time_str.strip().split(":")
    if len(parts) == 3:
        return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2].replace(",", "."))
    elif len(parts) == 2:
        return float(parts[0]) * 60 + float(parts[1].replace(",", "."))
    return 0.0

def validate_media_file(file_path: str, file_ext: str) -> Dict[str, Any]:
    """
    Validates media file existence, non-emptiness, maximum size, container integrity, and duration.
    """
    if not os.path.exists(file_path):
        raise AudioProcessingError("File not found on server.")
        
    file_size = os.path.getsize(file_path)
    if file_size == 0:
        raise AudioProcessingError("Uploaded file is empty (0 bytes).")
        
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    if file_size > max_bytes:
        raise AudioProcessingError(f"Uploaded file exceeds maximum allowed size ({settings.MAX_UPLOAD_SIZE_MB}MB).")
        
    ext = file_ext.lower().replace(".", "")
    audio_exts = ["mp3", "wav", "m4a", "ogg", "flac"]
    video_exts = ["mp4", "mkv", "webm", "mov", "avi"]
    text_exts = ["txt", "docx", "doc", "pdf", "srt", "vtt"]
    
    if ext not in audio_exts + video_exts + text_exts:
        raise AudioProcessingError(f"Unsupported media format: '.{ext}'. Supported formats: MP3, WAV, M4A, MP4, MKV, TXT, DOCX, PDF, SRT.")
        
    duration = 0.0
    if ext in audio_exts or ext in video_exts:
        # Check container using PyAV if available
        if av:
            try:
                with av.open(file_path) as container:
                    audio_streams = [s for s in container.streams if s.type == "audio"]
                    if not audio_streams:
                        raise AudioProcessingError(f"Speech-to-text failed: no audio stream found in {ext.upper()} container.")
                    if container.duration:
                        duration = float(container.duration) / float(av.time_base)
            except Exception as e:
                if isinstance(e, AudioProcessingError):
                    raise
                raise AudioProcessingError(f"Media file is corrupted or unreadable ({e}).")
        elif mutagen:
            try:
                media_info = mutagen.File(file_path)
                if media_info is not None and media_info.info is not None:
                    duration = getattr(media_info.info, "length", 0.0)
            except Exception as e:
                if ext == "wav":
                    try:
                        with wave.open(file_path, 'rb') as wf:
                            frames = wf.getnframes()
                            rate = wf.getframerate()
                            duration = frames / float(rate)
                    except Exception:
                        raise AudioProcessingError("Media file is corrupted: WAV header is unreadable.")
                else:
                    raise AudioProcessingError(f"Media file is corrupted or unreadable ({e}).")
                    
    return {
        "file_size": file_size,
        "extension": ext,
        "is_audio": ext in audio_exts,
        "is_video": ext in video_exts,
        "is_document": ext in text_exts,
        "duration_seconds": duration
    }

def convert_media_to_pcm_wav(file_path: str, output_wav_path: str) -> float:
    """
    Decodes audio from any supported media container (MP3, WAV, M4A, MP4, MKV, FLAC, OGG, WEBM)
    and resamples to 16,000 Hz, 16-bit Mono PCM WAV for Speech Recognition.
    Returns the duration in seconds.
    """
    if av is None:
        raise AudioProcessingError("Speech-to-text failed: PyAV library is required for audio decoding.")
        
    try:
        container = av.open(file_path)
    except Exception as e:
        raise AudioProcessingError(f"Speech-to-text failed: media container could not be opened ({e}).")
        
    audio_streams = [s for s in container.streams if s.type == "audio"]
    if not audio_streams:
        container.close()
        raise AudioProcessingError("Speech-to-text failed: no audio stream found in the uploaded file.")
        
    audio_stream = audio_streams[0]
    resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)
    
    total_samples = 0
    try:
        with wave.open(output_wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            
            for frame in container.decode(audio_stream):
                resampled_frames = resampler.resample(frame)
                if resampled_frames:
                    for rf in resampled_frames:
                        raw_bytes = rf.to_ndarray().tobytes()
                        wf.writeframes(raw_bytes)
                        total_samples += rf.samples
    except Exception as e:
        raise AudioProcessingError(f"Speech-to-text failed: audio stream could not be decoded ({e}).")
    finally:
        container.close()
        
    return total_samples / 16000.0

def load_audio_to_numpy_array(file_path: str) -> np.ndarray:
    """
    Decodes audio from any supported media container (MP3, WAV, M4A, MP4, MKV, FLAC, OGG, WEBM)
    using PyAV directly into a 16,000 Hz mono float32 NumPy array normalized to [-1.0, 1.0].
    Does not require an external ffmpeg.exe CLI on PATH.
    """
    if av is None:
        raise AudioProcessingError("Speech-to-text failed: PyAV library is required for audio decoding.")

        
    try:
        container = av.open(file_path)
    except Exception as e:
        raise AudioProcessingError(f"Speech-to-text failed: media container could not be opened ({e}).")
        
    audio_streams = [s for s in container.streams if s.type == "audio"]
    if not audio_streams:
        container.close()
        raise AudioProcessingError("Speech-to-text failed: no audio stream found in the uploaded file.")
        
    audio_stream = audio_streams[0]
    resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
    samples_list = []
    
    try:
        for frame in container.decode(audio_stream):
            resampled_frames = resampler.resample(frame)
            if resampled_frames:
                for rf in resampled_frames:
                    arr = rf.to_ndarray()
                    samples_list.append(arr.flatten())
    except Exception as e:
        raise AudioProcessingError(f"Speech-to-text failed: audio stream could not be decoded ({e}).")
    finally:
        container.close()
        
    if not samples_list:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(samples_list).astype(np.float32)

def transcribe_audio_file(file_path: str, file_ext: str, model_name: str = "tiny") -> str:
    """
    Executes speech-to-text on the given audio/video file.
    Transcodes MP3/M4A/MP4/MKV/WAV to 16kHz mono audio via PyAV and runs Whisper (or SpeechRecognition fallback).
    If speech-to-text encounters decoding errors or silence/unintelligible audio, raises a clear descriptive AudioProcessingError.
    """
    ext = file_ext.lower().replace(".", "")
    
    try:
        if whisper is not None and av is not None:
            try:
                # 1. Decode directly to 16kHz float32 NumPy array with PyAV
                audio_array = load_audio_to_numpy_array(file_path)
                if len(audio_array) == 0:
                    raise AudioProcessingError("Speech-to-text failed: audio stream contains no audio samples.")
                
                # Check for absolute silence
                if float((audio_array ** 2).mean()) < 1e-7:
                    raise AudioProcessingError("Speech-to-text failed: audio speech was unintelligible or contains only silence/noise.")
                    
                model = get_whisper_model(model_name)
                result = model.transcribe(audio_array, fp16=False)
                segments = result.get("segments", [])
                full_text = result.get("text", "").strip()
                
                if not full_text:
                    raise AudioProcessingError("Speech-to-text failed: audio speech was unintelligible or contains only silence/noise.")
                
                formatted_lines = []
                for seg in segments:
                    start_s = format_seconds(seg.get("start", 0.0))
                    end_s = format_seconds(seg.get("end", 0.0))
                    seg_text = seg.get("text", "").strip()
                    if seg_text:
                        formatted_lines.append(f"[{start_s} - {end_s}] Speaker 1: {seg_text}")
                
                if formatted_lines:
                    return "\n".join(formatted_lines)
                return full_text
            except AudioProcessingError:
                raise
            except Exception as e:
                raise AudioProcessingError(f"Speech-to-text failed: Whisper transcription error ({e})")
                
        elif sr is not None:
            temp_wav = file_path + ".converted.wav"
            try:
                convert_media_to_pcm_wav(file_path, temp_wav)
                recognizer = sr.Recognizer()
                with sr.AudioFile(temp_wav) as source:
                    audio_data = recognizer.record(source)
                    try:
                        text = recognizer.recognize_google(audio_data)
                        if not text.strip():
                            raise AudioProcessingError("Speech-to-text failed: audio speech was unintelligible or contains only silence/noise.")
                        return text
                    except sr.UnknownValueError:
                        raise AudioProcessingError("Speech-to-text failed: audio speech was unintelligible or contains only silence/noise.")
                    except sr.RequestError as e:
                        raise AudioProcessingError(f"Speech-to-text service network error: {e}")
            finally:
                if os.path.exists(temp_wav):
                    try:
                        os.remove(temp_wav)
                    except Exception:
                        pass
        else:
            raise AudioProcessingError("Speech-to-text failed: neither Whisper nor SpeechRecognition library is installed.")
    except AudioProcessingError:
        raise
    except Exception as e:
        raise AudioProcessingError(f"Speech-to-text failed: {e}")

def extract_text_from_file(file_path: str, file_type: str) -> str:
    """
    Extracts text from documents or transcribes audio/video files.
    """
    meta = validate_media_file(file_path, file_type)
    ext = meta["extension"]
    
    if ext == "pdf":
        try:
            reader = PdfReader(file_path)
            text = "\n".join([page.extract_text() or "" for page in reader.pages])
            if not text.strip():
                raise AudioProcessingError("Could not extract text: PDF contains no selectable text or scanned images.")
            return text
        except Exception as e:
            if isinstance(e, AudioProcessingError):
                raise
            raise AudioProcessingError(f"PDF extraction failed: {e}")
            
    elif ext in ["docx", "doc"]:
        try:
            doc = docx.Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            if not text.strip():
                raise AudioProcessingError("Document extraction failed: DOCX file is empty.")
            return text
        except Exception as e:
            if isinstance(e, AudioProcessingError):
                raise
            raise AudioProcessingError(f"DOCX extraction failed: {e}")
            
    elif ext in ["txt", "srt", "vtt"]:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
                if not content.strip():
                    raise AudioProcessingError("Uploaded text transcript is empty.")
                return content
        except Exception as e:
            if isinstance(e, AudioProcessingError):
                raise
            raise AudioProcessingError(f"Transcript read error: {e}")
            
    elif meta["is_audio"] or meta["is_video"]:
        return transcribe_audio_file(file_path, ext)
        
    raise AudioProcessingError(f"Unsupported file type: .{ext}")

def parse_transcript_text_to_segments(text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], float]:
    """
    Parses various meeting transcript formats into structured segments:
    - [00:02:15] Speaker 1: Text
    - Speaker 1 (00:02:15 - 00:02:30): Text
    - [00:02:15 - 00:02:30] Speaker 1: Text
    - Speaker 1: Text
    - SRT/VTT formatted transcripts
    - Unannotated paragraphs (auto-segmented with realistic timestamps & alternating speakers)
    """
    lines = text.strip().split("\n")
    segments = []
    speaker_map = {}
    current_time = 0.0
    
    pattern_bracket_ts = re.compile(r"^\[(\d{1,2}:\d{2}(?::\d{2})?)(?:\s*-\s*(\d{1,2}:\d{2}(?::\d{2})?))?\]\s*([^:]+?):\s*(.*)$")
    pattern_speaker_ts = re.compile(r"^([A-Za-z0-9\s_\-\.]+?)\s*(?:\[|\()(\d{1,2}:\d{2}(?::\d{2})?)(?:\s*-\s*(\d{1,2}:\d{2}(?::\d{2})?))?(?:\]|\)):\s*(.*)$")
    pattern_speaker_only = re.compile(r"^([A-Za-z0-9\s_\-\.]{2,30}):\s*(.*)$")
    pattern_srt = re.compile(r"^(\d{1,2}:\d{2}:\d{2}[,\.]\d{3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[,\.]\d{3})")
    
    segment_idx = 0
    i = 0
    total_lines = len(lines)
    
    while i < total_lines:
        line = lines[i].strip()
        if not line:
            i += 1
            continue
            
        m1 = pattern_bracket_ts.match(line)
        if m1:
            t_start_str = m1.group(1)
            t_end_str = m1.group(2)
            speaker_str = m1.group(3).strip()
            content = m1.group(4).strip()
            
            s_start = parse_time_str(t_start_str)
            s_end = parse_time_str(t_end_str) if t_end_str else s_start + max(5.0, len(content.split()) * 0.4)
            
            segments.append({
                "segment_index": segment_idx,
                "speaker_id": speaker_str,
                "speaker_name": speaker_str,
                "timestamp_start": format_seconds(s_start),
                "timestamp_end": format_seconds(s_end),
                "seconds_start": s_start,
                "seconds_end": s_end,
                "original_text": content,
                "clean_text": content
            })
            current_time = max(current_time, s_end)
            segment_idx += 1
            i += 1
            continue
            
        m2 = pattern_speaker_ts.match(line)
        if m2:
            speaker_str = m2.group(1).strip()
            t_start_str = m2.group(2)
            t_end_str = m2.group(3)
            content = m2.group(4).strip()
            
            s_start = parse_time_str(t_start_str)
            s_end = parse_time_str(t_end_str) if t_end_str else s_start + max(5.0, len(content.split()) * 0.4)
            
            segments.append({
                "segment_index": segment_idx,
                "speaker_id": speaker_str,
                "speaker_name": speaker_str,
                "timestamp_start": format_seconds(s_start),
                "timestamp_end": format_seconds(s_end),
                "seconds_start": s_start,
                "seconds_end": s_end,
                "original_text": content,
                "clean_text": content
            })
            current_time = max(current_time, s_end)
            segment_idx += 1
            i += 1
            continue
            
        m_srt = pattern_srt.match(line)
        if m_srt and i + 1 < total_lines:
            t_start_str = m_srt.group(1)
            t_end_str = m_srt.group(2)
            content_line = lines[i+1].strip()
            s_start = parse_time_str(t_start_str)
            s_end = parse_time_str(t_end_str)
            
            m_spk = pattern_speaker_only.match(content_line)
            if m_spk:
                speaker_str = m_spk.group(1).strip()
                content = m_spk.group(2).strip()
            else:
                speaker_str = "Speaker 1"
                content = content_line
                
            segments.append({
                "segment_index": segment_idx,
                "speaker_id": speaker_str,
                "speaker_name": speaker_str,
                "timestamp_start": format_seconds(s_start),
                "timestamp_end": format_seconds(s_end),
                "seconds_start": s_start,
                "seconds_end": s_end,
                "original_text": content,
                "clean_text": content
            })
            current_time = max(current_time, s_end)
            segment_idx += 1
            i += 2
            continue

        m3 = pattern_speaker_only.match(line)
        if m3 and len(m3.group(1).split()) <= 4 and not m3.group(1).lower().startswith(("http", "note", "warning", "objective", "agenda", "decision", "action")):
            speaker_str = m3.group(1).strip()
            content = m3.group(2).strip()
            
            s_start = current_time
            duration = max(4.0, len(content.split()) * 0.35)
            s_end = s_start + duration
            current_time = s_end
            
            segments.append({
                "segment_index": segment_idx,
                "speaker_id": speaker_str,
                "speaker_name": speaker_str,
                "timestamp_start": format_seconds(s_start),
                "timestamp_end": format_seconds(s_end),
                "seconds_start": s_start,
                "seconds_end": s_end,
                "original_text": content,
                "clean_text": content
            })
            segment_idx += 1
            i += 1
            continue

        s_start = current_time
        duration = max(5.0, len(line.split()) * 0.35)
        s_end = s_start + duration
        current_time = s_end
        
        default_speaker = f"Speaker {(segment_idx % 3) + 1}"
        segments.append({
            "segment_index": segment_idx,
            "speaker_id": default_speaker,
            "speaker_name": default_speaker,
            "timestamp_start": format_seconds(s_start),
            "timestamp_end": format_seconds(s_end),
            "seconds_start": s_start,
            "seconds_end": s_end,
            "original_text": line,
            "clean_text": line
        })
        segment_idx += 1
        i += 1

    for seg in segments:
        spk = seg["speaker_id"]
        if spk not in speaker_map:
            speaker_map[spk] = {
                "speaker_id": spk,
                "speaker_name": seg["speaker_name"],
                "utterance_count": 0,
                "speaking_time_seconds": 0.0
            }
        speaker_map[spk]["utterance_count"] += 1
        speaker_map[spk]["speaking_time_seconds"] += (seg["seconds_end"] - seg["seconds_start"])

    participants = list(speaker_map.values())
    total_duration = current_time
    
    return segments, participants, total_duration

