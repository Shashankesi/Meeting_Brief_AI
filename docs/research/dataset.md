# Research Dataset Specification & Methodology

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Dataset Architecture**: Multi-Speaker Real Meeting Corpus  
**Version**: 1.0.0 (Phase 11 Benchmark)

---

## 1. Dataset Design & Objective

The primary objective of this dataset is **scientific evaluation and benchmarking** of the Claim–Evidence–Temporal Verification Pipeline against standard Direct-LLM baselines.

> [!IMPORTANT]
> **No Foundation Model Training**: This project does NOT train or fine-tune foundation models (Whisper, Gemini, Claude, or acoustic separation models). The dataset is strictly curated for empirical evaluation, error analysis, and ablation validation.

---

## 2. Dataset Metadata Structure

Each meeting entity adheres to the following machine-readable structure:

```json
{
  "meeting_id": "M001",
  "title": "Database Architecture & Migration Sprint",
  "domain": "Software Project Meeting",
  "duration_seconds": 1920.0,
  "num_speakers": 4,
  "audio_format": "MP3 / 16 kHz Mono",
  "whisper_model": "tiny",
  "whisper_version": "openai-whisper 20250625",
  "dataset_split": "TEST",
  "ground_truth_status": "VERIFIED",
  "privacy_status": "LOCAL_PROCESSING",
  "is_anonymized": false,
  "is_demo": false
}
```

---

## 3. Dataset Splits

| Split | Target Percentage | Primary Purpose |
| :--- | :--- | :--- |
| **DEVELOPMENT** | 20% | Prompt calibration, threshold tuning, and error categorization |
| **TEST** | 80% | Unseen empirical benchmark evaluation across all ablation configurations (A0–A4) |

*Note*: If total meeting count is small ($N < 20$), evaluation is reported as descriptive analysis rather than over-claiming statistical significance.

---

## 4. Domain Diversity Taxonomy

The benchmark supports multi-domain conversational transcripts:
1. **Software Project Meeting**: Architectural trade-offs, sprint commitments, code reviews.
2. **Team Planning**: Resource allocation, milestone deadlines, cross-functional dependencies.
3. **Academic Discussion**: Research methodology, experimental results, peer critiques.
4. **Project Review**: Stakeholder deliverables, blocker escalations, risk registries.
5. **Client Discussion**: Requirements negotiation, scope agreements, deliverable deadlines.
6. **Brainstorming**: Open-ended exploration, preliminary proposals, tentative ideas.
7. **Technical Discussion**: Infrastructure scaling, security audits, database migration.

---

## 5. Human Ground-Truth Annotation Protocol

1. **Evidence Requirement**: Every gold-standard annotation MUST be anchored to $\ge 1$ explicit transcript utterance segment. Unanchored annotations are rejected by automated quality control.
2. **Decision Rule**: Only deliberate commitments and verified consensus statements are labeled as `Decision`. Suggestions (*"Maybe we could consider..."*) are excluded.
3. **Action Item Rule**: Tasks require verbal commitment. If the owner is not explicitly named, `owner = "Not specified"`. Never infer unstated owners.
4. **Deadline Rule**: Only annotate dates/days explicitly articulated (*"by Friday"*, *"next Monday"*).
5. **Conflict & Evolution Rule**: Conflicting statements are indexed with conflict type (`DECISION`, `OWNER`, `DEADLINE`, `COMMITMENT`) and resolved only upon explicit verbal agreement.

---

## 6. Privacy & Data Handling Policy

- **Local-Only Processing**: Ingested audio files are resampled and decoded in-process using PyAV and transcribed locally using CPU Whisper without external cloud uploads.
- **Privacy Redaction**: One-click participant pseudonymization (`Participant A`, `Participant B`) and regex redaction for email addresses and telephone numbers.
- **Consent Flags**: Every recording is tagged with `LOCAL_PROCESSING` or `EXTERNAL_API_PROCESSING` metadata.
