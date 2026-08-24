# Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction

A modular, production-ready, research-oriented platform for reliable automatic meeting brief generation. Features in-process media decoding, local Whisper speech recognition, speaker attribution, 11-class information extraction, bidirectional claim-level evidence attribution, temporal decision evolution tracking via finite state machines, semantic conflict detection, and systematic benchmark evaluation against baseline LLMs.

---

## 🔬 Core System Capabilities

1. **In-Process Audio Processing (PyAV)**: Direct C-binding demuxing and resampling of multi-format media (`.wav`, `.mp3`, `.m4a`, `.mp4`, `.mkv`, `.flac`, `.ogg`, `.webm`) to 16 kHz mono `float32` arrays without external `ffmpeg.exe` dependencies.
2. **Local Whisper Speech Recognition**: Thread-safe cached singleton running OpenAI Whisper (`tiny`/`base`) locally on CPU—ensuring zero audio or transcript transmission to third-party cloud speech APIs.
3. **Semantic Commitment Validation (Phase 21)**: Multi-factor validation layer evaluating task presence, responsible actors, and future intent while penalizing conversational chatter (*"I'll type this in here"*), social statements (*"hoping to celebrate him later"*), and speculative discussions.
4. **Structured Executive Summarization (Phase 21)**: Verifies sentence-level claim grounding to prevent LLM hallucinations, cleanly organizing output into Meeting At A Glance, Key Outcomes, Decisions, Action Items, Risks, and AI Recommendations.
5. **Speaker Attribution & Segmentation**: Preserves dialogue turns, speaker identities, and exact timestamp spans with transparent single-stream attribution disclaimers.
6. **11-Class Information Extraction**: Structured parsing for Decisions, Action Items, Topics, Questions, Answers, Risks, Blockers, Unresolved Issues, Recommendations, General Statements, and Summary Statements.
7. **Bidirectional Claim–Evidence Graph**: Anchors every decision, action item, deadline, and risk to exact transcript segment IDs and verbatim quotes.
8. **Temporal Decision Evolution (FSM)**: Models multi-turn conversational lifecycles (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`) to prevent obsolete early proposals from contaminating the final brief.
9. **Semantic Conflict Detection**: Detects and preserves contradictory deadlines and disputed ownership claims, categorizing them as `OPEN` or `RESOLVED`.
10. **Explainable User Experience (Phase 21)**: Meeting At A Glance dashboard, transparent *"Needs Review"* and *"Filtered from Final Brief"* audit sections, and verifiable evidence jump-links.
11. **Automated Hallucination Prevention**: Automatically scores claims into `SUPPORTED` and `UNSUPPORTED`, enforcing transparent `"Evidence unavailable"` disclosures for unbacked assertions.
12. **Data Mode Isolation**: Strict segregation between `User Mode` (private uploads), `Research Benchmark` (frozen test sets and ground-truth metrics), and `Demo Dataset`.

---

## 🏗️ System Architecture

```
[ Real Meeting Audio / Media / Text ]
                 │
                 ▼
[ In-Process PyAV Resampling (16 kHz Mono float32) ]
                 │
                 ▼
[ Local OpenAI Whisper CPU Transcription ]
                 │
                 ▼
[ Speaker Attribution & Turn Segmentation ]
                 │
                 ▼
[ 11-Class Taxonomy Information Extractor ]
                 │
                 ▼
[ Claim–Evidence Verification Graph & Sufficiency Scorer ]
                 │
                 ▼
[ Temporal Evolution FSM & Conflict Engine ]
                 │
                 ▼
[ Verified Executive Brief Synthesizer ]
                 │
                 ▼
[ Relational Persistence (SQLite / PostgreSQL) & React Dashboard ]
```

---

## 🚀 Quickstart & Local Setup

### 1. Prerequisites
- **Python**: 3.10+
- **Node.js**: 18+

### 2. Environment Configuration
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```
Key configuration settings in `.env`:
```ini
ENVIRONMENT=development
LOG_LEVEL=INFO
ALLOWED_ORIGINS=*
DATABASE_URL=sqlite:///./meeting_brief.db
UPLOAD_DIR=./uploads
EXPORT_DIR=./exports

WHISPER_MODEL=tiny
WHISPER_DEVICE=cpu
MAX_UPLOAD_SIZE_MB=250
```

### 3. Backend Setup & Run
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```
- API server runs at: `http://127.0.0.1:8000`
- Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`
- Health check: `http://127.0.0.1:8000/health`

### 4. Frontend Setup & Run
```bash
cd frontend
npm install
npm run dev
```
- Frontend application runs at: `http://localhost:5173`

---

## 🧪 Testing & Verification

Run the full automated backend test suite (111 tests):
```bash
cd backend
python -m pytest tests -v
```

Build the production frontend bundle:
```bash
cd frontend
npm run build
```

---

## 📊 Application Modes

1. **User Mode (`?mode=user`)**:
   - Clean production interface for uploading real meetings.
   - Starts empty without fake or placeholder meetings.
   - Real-time processing telemetry, interactive transcript viewer, and click-to-evidence navigation.
2. **Research Benchmark (`?mode=research`)**:
   - Curated research corpus with frozen Development (20%) and Test (80%) splits.
   - Ground-truth annotation studio, Cohen's $\kappa$ agreement tracking, and A0–A4b ablation engine.
3. **Demo Mode (`?mode=demo`)**:
   - Pre-loaded multi-speaker meeting scenarios for offline demonstrations.

---

## 📑 Research & Patent Documentation

- **Research Papers & Methodology**: Located in `docs/paper/` and `docs/research/`.
- **Patent Evidence Package**: Located in `docs/phase18/patent_evidence_package.md` and `docs/patent/`.
- **System Algorithms**: Located in `docs/phase18/final_algorithm.md`.
- **Error Analysis Taxonomy**: Located in `docs/phase18/final_error_analysis.md`.
- **Teacher Demo Script & Q&A**: Located in `docs/phase18/teacher_demo_script.md` and `docs/phase18/teacher_qa.md`.

---

## ⚠️ Known Limitations

- **Benchmark Scale**: Current research benchmark reflects $N=5$ curated technical sessions. Statistical generalization across wider commercial domains is ongoing work.
- **CPU Transcription Latency**: Whisper CPU transcription requires ~0.8s–1.8s per minute of speech.
- **Speaker Attribution**: Uses acoustic segment alignment and heuristic turn formatting rather than proprietary neural voice embedding clustering.
