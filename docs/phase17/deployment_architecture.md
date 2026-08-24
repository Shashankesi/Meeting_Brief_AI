# Deployment Architecture & Production Operations Guide

## 1. System Architecture

```
                    ┌─────────────────────────┐
                    │  React + Vite Frontend  │
                    │   (Port 5173 / Static)  │
                    └────────────┬────────────┘
                                 │ HTTP / REST
                                 ▼
                    ┌─────────────────────────┐
                    │    FastAPI Backend      │
                    │     (Port 8000)         │
                    └──────┬───────────┬──────┘
                           │           │
           ┌───────────────┴───┐   ┌───┴───────────────┐
           │ PyAV + Whisper    │   │ SQLite / Postgres │
           │ (CPU In-Process)  │   │ Database Engine   │
           └───────────────────┘   └───────────────────┘
```

---

## 2. Environment Configuration

Create `.env` based on `.env.example`:
```bash
ENVIRONMENT=production
LOG_LEVEL=INFO
ALLOWED_ORIGINS=http://localhost:5173,https://yourdomain.com
DATABASE_URL=sqlite:///./meeting_brief.db
UPLOAD_DIR=./uploads
EXPORT_DIR=./exports

WHISPER_MODEL=tiny
WHISPER_DEVICE=cpu
MAX_UPLOAD_SIZE_MB=250
```

---

## 3. Build & Run Commands

### Backend
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
```

### Frontend
```bash
cd frontend
npm install
npm run build
# Production static preview or serve via Nginx / Cloudflare Pages
npx vite preview --port 5173 --host
```

---

## 4. Health Check Monitoring
Verify system status:
```bash
curl http://localhost:8000/health
```
Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "whisper": "available",
  "whisper_model": "tiny",
  "whisper_device": "cpu",
  "version": "1.0.0",
  "environment": "production"
}
```
