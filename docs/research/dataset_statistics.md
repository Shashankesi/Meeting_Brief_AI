# Research Dataset Statistics & Demographic Characterization

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Dataset Benchmark Version**: v1.0.0 (Phase 14 Empirical Verification)

---

## 1. Corpus Demographics & Aggregate Metrics

| Metric | Empirical Measured Value | Notes & Documentation |
| :--- | :--- | :--- |
| **Total Real Meetings ($N$)** | 1 | Verified Ingested Benchmark Session |
| **Verified Ground Truth Meetings** | 1 | 100% human-verified ground truth annotations |
| **Double-Annotated Meetings** | 0 (Single Annotator Baseline) | Inter-annotator agreement infrastructure verified |
| **Minimum Target Size** | 20 | **DATASET EXPANSION REQUIRED (1 / 20)** |
| **Total Audio Duration** | 0h 5m 30s (330.0s) | PyAV 16 kHz in-process decoded |
| **Average Meeting Duration** | 330.0 seconds | High turn density (13 turns) |
| **Median Meeting Duration** | 330.0 seconds | Single session baseline |
| **Identified Speakers** | 3 distinct roles | Rahul (Lead Arch), Shashank (Backend), Elena (DevOps) |
| **Domain Coverage** | Software Project Meeting | Sprint architecture sync & database migration |
| **Audio Format & Quality** | WAV / GOOD (100%) | 16 kHz mono float32 |
| **Consent & Provenance** | CONSENT_CONFIRMED (100%) | Internal research meeting corpus |
| **Privacy / Redaction** | LOCAL_PROCESSING (100%) | Anonymizable with PII masking |

---

## 2. Ground Truth Entity Frequency Audit

| Entity Category | Total Verified Count | Evidence Citation Rate | Verification Status |
| :--- | :--- | :--- | :--- |
| **Decisions** | 1 | 100.0% | `FINAL_DECISION` (Consensus verified) |
| **Action Items** | 3 | 100.0% | All assigned with explicit owners & deadlines |
| **Risks** | 1 | 100.0% | Payment webhook duplicate callback risk |
| **Questions** | 1 | 100.0% | Schema migration contingency question |
| **Unresolved Issues** | 1 | 100.0% | Redis idempotency vs in-memory queue |
| **Architectural Conflicts** | 1 | 100.0% | `DECISION_CONFLICT` (Resolved via staging mitigation) |
| **Decision Evolution Stages** | 4 stages | 100.0% | `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION` |
| **Action Lineage Amendments** | 1 lineage update | 100.0% | Friday vs Monday documentation commitment |

---

## 3. Data Integrity & Safeguards
- **Zero Hallucination Grounding**: Every ground-truth record is bidirectionally linked to transcript segment indices and verbatim speaker utterances.
- **No Fabricated Data**: Metrics represent exact empirical extractions without synthetic padding or artificial rebalancing.
