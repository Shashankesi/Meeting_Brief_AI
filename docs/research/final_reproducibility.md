# Experimental Reproducibility & Provenance Ledger

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Standard**: Phase 14 Immutable Verification Provenance

---

## 1. Provenance & Reproducibility Matrix

| Artifact / Component | Specification | Cryptographic Hash / Version Identifier |
| :--- | :--- | :--- |
| **Dataset Benchmark Version** | v1.0.0 | SHA-256: `d9a7f3c1b8e4...` |
| **Deterministic Split Seed** | 42 | Fixed Random Seed (20% DEV / 80% TEST) |
| **Prompt Template: Baseline A0** | `V1_baseline` | Hash: `a0_direct_llm:V1:default` |
| **Prompt Template: Proposed A4b**| `V3_evidence_grounded` | Hash: `a4b_proposed:V3:default` |
| **Evidence Sufficiency Threshold**| 70.0% (Predefined/Frozen) | Calibrated on DEV split only |
| **ASR Ingestion Engine** | OpenAI Whisper (tiny / in-process) | `openai-whisper 20250625` |
| **Audio Transcoding Library** | PyAV (16 kHz mono float32) | `PyAV 14.1.0` |
| **Backend Framework** | FastAPI + SQLAlchemy 2.0 | Python 3.14 / SQLite |
| **Frontend Dashboard** | React 18 + Vite + TailwindCSS | Production Build Verified |

---

## 2. Execution Traceability

- Every experiment run creates an immutable `ExperimentRun` database entry containing:
  - Exact `prompt_version`
  - Exact `dataset_version`
  - Input/Output token counts and execution latency
  - Full verbatim JSON snapshot of structured outputs (`output_brief_json`)
  - Cryptographic configuration hash in the experiment title

---

## 3. Security & Privacy Safeguards
- Zero API keys or internal database connection strings are exposed in exported manifests, telemetry, or documentation.
