# Complete Reproducibility & Environment Specification Package

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Target**: Complete operational and experimental reproducibility.

---

## 1. System & Runtime Environment

- **Operating System**: Windows 10 / 11, Linux (Ubuntu 22.04 LTS), macOS (Darwin 23.x).
- **Python Version**: Python 3.10.x / 3.11.x (tested on 3.11).
- **Node.js Runtime**: Node.js v18.x / v20.x (tested on v20.x), npm v10.x.

---

## 2. Core Python Dependencies (`backend/requirements.txt`)

- `fastapi >= 0.110.0`
- `uvicorn[standard] >= 0.28.0`
- `sqlalchemy >= 2.0.28`
- `pydantic >= 2.6.4`
- `openai-whisper >= 20231117`
- `av >= 11.0.0` (PyAV FFmpeg C-bindings)
- `torch >= 2.2.0` (CPU / CUDA compatible)
- `numpy >= 1.26.4`
- `scikit-learn >= 1.4.1`
- `python-multipart >= 0.0.9`
- `pytest >= 8.1.1`
- `httpx >= 0.27.0`

---

## 3. Frontend Dependencies (`frontend/package.json`)

- `react ^18.2.0`
- `react-dom ^18.2.0`
- `vite ^5.2.0`
- `typescript ^5.2.2`
- `tailwindcss ^3.4.1`
- `lucide-react ^0.359.0`
- `axios ^1.6.8`

---

## 4. Key Algorithmic Parameters & Deterministic Thresholds

| Parameter Name | Value | Purpose |
|---|---|---|
| `AUDIO_SAMPLE_RATE` | `16,000 Hz` | Standard ASR sampling rate for Whisper input |
| `AUDIO_CHANNELS` | `1 (Mono)` | Single-channel downmixing for speaker attribution |
| `AUDIO_DTYPE` | `float32` | Floating-point amplitude normalization in `[-1.0, 1.0]` |
| `WHISPER_DEFAULT_MODEL` | `"tiny"` | Default lightweight local CPU model (39M parameters) |
| `WHISPER_DEVICE` | `"cpu"` | Local CPU tensor execution without GPU requirements |
| `EVIDENCE_SIMILARITY_THRESHOLD` | `0.35` | Minimum token overlap for evidence classification |
| `MAX_UPLOAD_SIZE_MB` | `250` | File ingestion size limit |
| `DATASET_TEST_SPLIT_RATIO` | `0.80` | 80% TEST partition, 20% DEVELOPMENT partition |
| `DETERMINISTIC_SEED` | `42` | Random seed for reproducible dataset partitioning |

---

## 5. Verification Commands

### Full Backend PyTest Suite
```bash
cd backend
python -m pytest tests/ -v
```
*Expected Result*: 111 passed, 0 failed.

### Frontend Production Build
```bash
cd frontend
npm run build
```
*Expected Result*: Clean build with 0 TypeScript/build errors.

### Health Endpoint Check
```bash
curl http://127.0.0.1:8000/health
```
*Expected Result*: `{"status": "healthy", "database": "connected", "whisper": "available", "version": "1.0.0"}`
