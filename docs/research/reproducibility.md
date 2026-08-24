# Research Reproducibility Specification

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Benchmark Version**: 1.0.0

---

## 1. Environment & Pinned Dependencies

```text
Operating System: Windows 11 (64-bit)
Python Runtime: 3.14.3
PyAV In-Process Decoding: 18.1.0
PyTorch Backend: 2.13.0+cpu
OpenAI Whisper: openai-whisper 20250625
FastAPI Framework: 0.115.0+
SQLAlchemy ORM: 2.0.0+
```

---

## 2. Deterministic Execution Parameters

| Parameter | Value | Justification |
| :--- | :--- | :--- |
| **Whisper Model** | `tiny` (CPU Float32) | Consistent cross-platform deterministic speech transcription |
| **Audio Resampling** | 16,000 Hz, 1-channel Mono | In-process float32 NumPy array streaming without external CLI binary |
| **LLM Temperature** | `0.0` (Heuristic/Deterministic) | Eliminates stochastic variation across ablation runs |
| **Evidence Sufficiency Threshold** | $S_{\text{evidence}} \ge 70.0$ | Predefined calibration freeze; never tuned on TEST split |
| **Token Overlap Match Threshold** | $\theta \ge 0.35$ | Deterministic attribute and token matching |

---

## 3. Cryptographic Experiment Hashing

Every execution run records a SHA-256 configuration hash:
$$\text{Hash} = \text{SHA256}(\text{Pipeline} \parallel \text{Prompt ID} \parallel \text{Provider} \parallel \text{Model} \parallel \text{Meeting ID})_{[:16]}$$

Historical runs are stored immutably in SQLite `experiment_runs` and are never overwritten.
