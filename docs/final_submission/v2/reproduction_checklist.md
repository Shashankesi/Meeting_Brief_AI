# Independent Researcher Reproduction Checklist

**Manuscript Title**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Target Package**: `docs/final_submission/v2/`  

---

## 1. System Setup & Installation
```bash
# 1. Clone repository
git clone https://github.com/[anonymous-org]/meeting-brief-ai.git
cd meeting-brief-ai

# 2. Setup Python environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt

# 3. Setup Frontend environment
cd frontend
npm install
cd ..
```

---

## 2. Running Regression Tests
```bash
# Run all 111 backend tests (verifies Whisper, PyAV, Graph, FSM, and Benchmark)
cd backend
python -m pytest tests/ -v
```

---

## 3. Launching End-to-End Application
```bash
# Start FastAPI backend
cd backend
python -m uvicorn app.main:app --reload --port 8000

# In separate terminal, start Vite frontend
cd frontend
npm run dev
```

---

## 4. Reproducing Frozen Benchmark Results
```bash
# Run ablation reproduction test suite
cd backend
python -m pytest tests/test_benchmark_evaluation_phase14.py -v
```
