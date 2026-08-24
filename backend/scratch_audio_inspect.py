import av
import os
import sys
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

file_path = r"c:\Users\Shashank\OneDrive\Desktop\Meeting_Brief_AI\backend\uploads\1787488559_Business_English_Conversation_Practice_Listening___Speaking_Skills_Supply_Chain_Optimization_-_Business_English_Channel__128k_.mp3"

print("File exists:", os.path.exists(file_path))
print("File size (bytes):", os.path.getsize(file_path))

try:
    container = av.open(file_path)
    print("Container format:", container.format.name, container.format.long_name)
    print("Container duration (sec):", float(container.duration / av.time_base) if container.duration else "Unknown")
    print("Container metadata:", container.metadata)
    
    print("Streams count:", len(container.streams))
    audio_streams = [s for s in container.streams if s.type == 'audio']
    print("Audio streams count:", len(audio_streams))
    
    for idx, s in enumerate(audio_streams):
        print(f"\nAudio stream #{idx}:")
        print(f"  Codec: {s.codec_context.name} ({s.codec_context.codec.long_name})")
        print(f"  Sample rate: {s.codec_context.sample_rate}")
        print(f"  Channels: {s.codec_context.channels}")
        print(f"  Channel layout: {s.codec_context.layout}")
        print(f"  Bitrate: {s.codec_context.bit_rate}")
        print(f"  Duration (stream): {float(s.duration * s.time_base) if s.duration else 'Unknown'}")
        print(f"  Metadata: {s.metadata}")
        
    # Read frames and calculate energy / frame stats
    total_frames = 0
    total_samples = 0
    energies = []
    skipped_frames = 0
    warnings = []
    
    resampler = av.AudioResampler(format='fltp', layout='mono', rate=16000)
    mono_16k_samples = []
    
    container.seek(0)
    for frame in container.decode(audio=0):
        total_frames += 1
        total_samples += frame.samples
        arr = frame.to_ndarray()
        # energy (RMS)
        rms = np.sqrt(np.mean(arr**2))
        energies.append(rms)
        
        resampled_frames = resampler.resample(frame)
        for rf in resampled_frames:
            mono_16k_samples.append(rf.to_ndarray().flatten())
            
    # flush resampler
    rest = resampler.resample(None)
    for rf in rest:
        mono_16k_samples.append(rf.to_ndarray().flatten())
        
    full_audio = np.concatenate(mono_16k_samples)
    print(f"\nTotal decoded frames: {total_frames}")
    print(f"Total original samples: {total_samples}")
    print(f"Resampled 16kHz mono shape: {full_audio.shape}")
    print(f"Duration from 16kHz samples: {len(full_audio) / 16000.0:.2f} seconds")
    print(f"Average frame RMS energy: {np.mean(energies):.6f}")
    print(f"Min frame RMS: {np.min(energies):.6f}, Max frame RMS: {np.max(energies):.6f}")
    print(f"Zero samples / silence fraction (RMS < 1e-4): {np.mean([e < 1e-4 for e in energies]):.4f}")
    print("Warnings / errors encountered: None")
except Exception as e:
    print("Error during audio inspection:", e)
