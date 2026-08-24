# Reproducibility & Environment Specification (Submission v2)

## 1. System & Runtime Environment
- **Python**: Python 3.10+ / 3.11 (tested on 3.11.8).
- **Node.js**: Node.js v18.x / v20.x, npm v10.x.
- **Operating System**: Windows 10/11, Linux (Ubuntu 22.04 LTS), macOS (Darwin 23.x).

---

## 2. Core Dependencies
- `openai-whisper == 20231117`
- `av == 11.0.0` (PyAV FFmpeg C-bindings)
- `torch >= 2.2.0` (CPU execution)
- `fastapi >= 0.110.0`
- `sqlalchemy >= 2.0.28`
- `pydantic >= 2.6.4`
- `numpy >= 1.26.4`
- `scikit-learn >= 1.4.1`

---

## 3. Algorithmic Parameters & Deterministic Configurations
- `AUDIO_SAMPLING_RATE`: `16,000 Hz`
- `AUDIO_CHANNELS`: `1 (Mono)`
- `AUDIO_DTYPE`: `float32 [-1.0, 1.0]`
- `WHISPER_MODEL`: `"tiny"` (39M parameters, CPU)
- `WHISPER_DEVICE`: `"cpu"`
- `EVIDENCE_OVERLAP_THRESHOLD` ($\theta$): `0.35`
- `DETERMINISTIC_SEED`: `42`
- `DATASET_SPLIT_RATIO`: `80% TEST` / `20% DEV`

---

## 4. Verification Execution Commands
```bash
# Execute full backend test suite (111 passed)
cd backend
python -m pytest tests/ -v

# Build production frontend bundle
cd frontend
npm run build
```
