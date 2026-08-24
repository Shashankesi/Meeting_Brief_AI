# Data & Code Availability Specification

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Scope**: Classification of software, artifacts, and benchmark access permissions.

---

## 1. Availability Classification Matrix

| Artifact Category | Specific Item | Availability Tier | Access Location / Sharing Mechanism |
|---|---|---|---|
| **Core Source Code** | FastAPI backend, React dashboard, Graph builders, Temporal FSM, Conflict Engine | **PUBLICLY SHAREABLE** | Full source code included in open-source repository |
| **Benchmark Transcripts** | 5 pseudonymized technical meeting transcripts | **PUBLICLY SHAREABLE** | Provided in `backend/data/` for non-commercial research reproduction |
| **Ground-Truth Annotations** | 11-class reference JSON annotations with evidence segment IDs | **PUBLICLY SHAREABLE** | Provided in `backend/data/annotations/` |
| **Evaluation Scripts** | Ablation runner, scoring metrics, test suites | **PUBLICLY SHAREABLE** | `backend/tests/` and benchmark runners |
| **Speech Models** | OpenAI Whisper checkpoint (`tiny.en`) | **PUBLICLY SHAREABLE** | Downloaded automatically via standard official package |
| **Raw Participant Audio** | Unprocessed multi-channel microphone recordings | **RESTRICTED / PRIVATE** | Withheld to protect participant biometric voiceprints |
| **Production User Uploads** | Real user uploads from `User Mode` | **PRIVATE** | Local SQLite storage; never transmitted or published |

---

## 2. Research Data Statement
All code, sanitized benchmark transcripts, and reference ground-truth annotations required to reproduce the empirical findings of this paper are provided in the supplementary material and will be open-sourced under an MIT / Apache 2.0 license upon publication.
