import sys
import platform
import os

def check_environment():
    print("=" * 60)
    print("Meeting Brief AI - Environment & Dependency Diagnostic")
    print("=" * 60)
    
    # 1. System & Python
    print(f"Python Version    : {sys.version.split()[0]} ({platform.architecture()[0]})")
    print(f"Python Executable : {sys.executable}")
    print(f"Operating System  : {platform.system()} {platform.release()} ({platform.version()})")
    print(f"Platform Machine  : {platform.machine()}")
    
    # 2. PyAV
    try:
        import av
        print(f"PyAV Version      : {av.__version__} (OK)")
    except ImportError as e:
        print(f"PyAV Version      : NOT INSTALLED ({e})")
        
    # 3. PyTorch
    try:
        import torch
        cuda_avail = torch.cuda.is_available()
        device_str = "CUDA" if cuda_avail else "CPU"
        print(f"PyTorch Version   : {torch.__version__} (Device: {device_str})")
    except ImportError as e:
        print(f"PyTorch Version   : NOT INSTALLED ({e})")
        
    # 4. Whisper
    try:
        import whisper
        whisper_file = getattr(whisper, "__file__", "installed")
        print(f"Whisper Package   : openai-whisper (OK, path: {whisper_file})")
    except ImportError as e:
        print(f"Whisper Package   : NOT INSTALLED ({e})")
        
    # 5. Core Application Dependencies
    core_deps = [
        ("FastAPI", "fastapi"),
        ("Uvicorn", "uvicorn"),
        ("SQLAlchemy", "sqlalchemy"),
        ("Pydantic", "pydantic"),
        ("PyPDF", "pypdf"),
        ("python-docx", "docx"),
        ("rouge-score", "rouge_score"),
        ("HTTPX", "httpx"),
        ("NumPy", "numpy"),
        ("PyTest", "pytest"),
        ("Mutagen", "mutagen"),
        ("SpeechRecognition", "speech_recognition"),
    ]
    
    print("-" * 60)
    print("Core Application Dependencies:")
    for display_name, mod_name in core_deps:
        try:
            mod = __import__(mod_name)
            ver = getattr(mod, "__version__", "available")
            print(f"  - {display_name:<18} : {ver}")
        except ImportError:
            print(f"  - {display_name:<18} : NOT INSTALLED")
            
    print("=" * 60)

if __name__ == "__main__":
    check_environment()
