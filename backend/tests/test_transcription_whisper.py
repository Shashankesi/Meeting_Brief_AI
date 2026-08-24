import pytest
import os
import wave
import struct
import math
import numpy as np
from unittest.mock import MagicMock, patch

from app.services.transcription import (
    get_whisper_model,
    validate_media_file,
    convert_media_to_pcm_wav,
    load_audio_to_numpy_array,
    transcribe_audio_file,
    parse_transcript_text_to_segments,
    AudioProcessingError
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def create_dummy_wav(file_path: str, duration_sec: float = 1.0, sample_rate: int = 16000, amplitude: float = 0.0):
    """Helper to generate a small PCM WAV file."""
    total_samples = int(duration_sec * sample_rate)
    with wave.open(file_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for i in range(total_samples):
            val = int(32767.0 * amplitude * math.sin(2.0 * math.pi * 440.0 * (i / sample_rate))) if amplitude > 0 else 0
            wf.writeframes(struct.pack("<h", val))

# ---------------------------------------------------------------------------
# Test 1: Whisper dependency & import
# ---------------------------------------------------------------------------

def test_whisper_import_and_availability():
    """Verifies that the openai-whisper library is importable in the environment."""
    import whisper
    assert whisper is not None
    assert hasattr(whisper, "load_model")
    assert hasattr(whisper, "transcribe")

# ---------------------------------------------------------------------------
# Test 2: Transcription Service Model Initialization
# ---------------------------------------------------------------------------

def test_whisper_model_initialization():
    """Verifies that get_whisper_model loads on CPU without errors."""
    model = get_whisper_model("tiny")
    assert model is not None
    assert str(model.device).startswith("cpu")

# ---------------------------------------------------------------------------
# Test 3: Transcript Parser & Timestamp Handling
# ---------------------------------------------------------------------------

def test_transcript_parser_timestamp_handling():
    """Verifies parsing of timestamped transcript strings into structured segments."""
    sample_text = (
        "[00:01:10 - 00:01:25] Rahul: We agreed to migrate the database cluster to PostgreSQL.\n"
        "[00:01:25 - 00:01:40] Elena: I'll prepare the migration script by Monday."
    )
    segments, speakers, total_sec = parse_transcript_text_to_segments(sample_text)
    
    assert len(segments) == 2
    assert len(speakers) == 2
    assert segments[0]["speaker_name"] == "Rahul"
    assert segments[0]["timestamp_start"] == "00:01:10"
    assert segments[0]["timestamp_end"] == "00:01:25"
    assert "PostgreSQL" in segments[0]["clean_text"]
    assert segments[1]["speaker_name"] == "Elena"
    assert segments[1]["timestamp_start"] == "00:01:25"
    assert segments[1]["timestamp_end"] == "00:01:40"
    assert "Monday" in segments[1]["clean_text"]
    assert total_sec >= 100.0

# ---------------------------------------------------------------------------
# Test 4: PyAV Audio Decoding to 16kHz float32 NumPy Array
# ---------------------------------------------------------------------------

def test_pyav_audio_decoding_to_numpy(tmp_path):
    """Verifies that PyAV correctly decodes media containers to 16kHz float32 arrays."""
    wav_file = str(tmp_path / "test_audio.wav")
    create_dummy_wav(wav_file, duration_sec=1.5, sample_rate=16000, amplitude=0.2)
    
    meta = validate_media_file(wav_file, "wav")
    assert meta["is_audio"] is True
    assert meta["duration_seconds"] == pytest.approx(1.5, rel=0.1)
    
    audio_arr = load_audio_to_numpy_array(wav_file)
    assert isinstance(audio_arr, np.ndarray)
    assert audio_arr.dtype == np.float32
    assert len(audio_arr) == int(1.5 * 16000)

# ---------------------------------------------------------------------------
# Test 5: Silent / Unintelligible Audio Diagnostic Handling
# ---------------------------------------------------------------------------

def test_silent_audio_raises_diagnostic_error(tmp_path):
    """Verifies that pure silence raises an explicit AudioProcessingError instead of faking text."""
    silent_wav = str(tmp_path / "silent.wav")
    create_dummy_wav(silent_wav, duration_sec=2.0, sample_rate=16000, amplitude=0.0)
    
    with pytest.raises(AudioProcessingError) as exc_info:
        transcribe_audio_file(silent_wav, "wav", model_name="tiny")
    
    err_msg = str(exc_info.value).lower()
    assert "unintelligible" in err_msg or "silence" in err_msg

# ---------------------------------------------------------------------------
# Test 6: Mocked Whisper Transcription Flow
# ---------------------------------------------------------------------------

def test_whisper_transcription_mocked(tmp_path):
    """Verifies transcription formatting from Whisper segments."""
    tone_wav = str(tmp_path / "tone.wav")
    create_dummy_wav(tone_wav, duration_sec=2.0, sample_rate=16000, amplitude=0.5)
    
    mock_result = {
        "text": " We agreed to prioritize the Q3 milestone.",
        "segments": [
            {
                "start": 0.0,
                "end": 2.0,
                "text": " We agreed to prioritize the Q3 milestone."
            }
        ]
    }
    
    mock_model = MagicMock()
    mock_model.transcribe.return_value = mock_result
    
    with patch("app.services.transcription.get_whisper_model", return_value=mock_model):
        result = transcribe_audio_file(tone_wav, "wav", model_name="tiny")
        assert "[00:00:00 - 00:00:02]" in result
        assert "Speaker 1: We agreed to prioritize the Q3 milestone." in result

# ---------------------------------------------------------------------------
# Test 7: Non-audio/Corrupted file rejection
# ---------------------------------------------------------------------------

def test_corrupted_or_empty_media_rejection(tmp_path):
    """Verifies that empty or invalid files raise explicit diagnostic errors."""
    empty_file = str(tmp_path / "empty.wav")
    with open(empty_file, "wb") as f:
        pass
        
    with pytest.raises(AudioProcessingError) as exc_info:
        validate_media_file(empty_file, "wav")
    assert "empty" in str(exc_info.value).lower()
