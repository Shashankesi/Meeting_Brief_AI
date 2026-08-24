import os
import math
import wave
import struct

def generate_synthetic_wav_file(file_path: str, duration_sec: float = 3.0, sample_rate: int = 16000) -> str:
    """
    Generates a valid 16kHz mono 16-bit PCM WAV audio file with modulated tones
    suitable for testing PyAV decoding and Whisper container pipelines without committing external binary media.
    """
    os.makedirs(os.path.dirname(os.path.abspath(file_path)), exist_ok=True)
    num_samples = int(sample_rate * duration_sec)
    
    with wave.open(file_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        
        # Generate multi-frequency modulated audio tone (speech band: 300Hz - 2500Hz)
        frames = bytearray()
        for i in range(num_samples):
            t = float(i) / sample_rate
            # Fundamental frequency + formant harmonic modulation
            f0 = 220.0 + 50.0 * math.sin(2.0 * math.pi * 2.0 * t)
            val = 0.5 * math.sin(2.0 * math.pi * f0 * t) + 0.25 * math.sin(2.0 * math.pi * 2.0 * f0 * t)
            # Envelope (attack & decay)
            envelope = min(1.0, max(0.0, 5.0 * t)) * min(1.0, max(0.0, 5.0 * (duration_sec - t)))
            sample = int(val * envelope * 16384.0)
            frames.extend(struct.pack("<h", sample))
            
        wf.writeframes(frames)
        
    return file_path

if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_file = os.path.join(out_dir, "test_meeting.wav")
    generate_synthetic_wav_file(out_file, duration_sec=4.0)
    print(f"Generated test WAV at: {out_file}")
