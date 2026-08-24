# Validation Boundary: Engineering Validation vs. Research Benchmark

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Purpose**: Establishing a strict epistemological boundary between Engineering Execution and Scientific Benchmark Evaluation.

---

## 1. Conceptual Distinction

```
┌────────────────────────────────────────────────────────┐
│           1. REAL MEETING ENGINEERING VALIDATION        │
├────────────────────────────────────────────────────────┤
│ • Objective: Verify that the end-to-end software       │
│   pipeline functions reliably on arbitrary user media.  │
│ • Input: User audio/video file (WAV, MP3, MP4, etc.).   │
│ • Outputs: PyAV decode -> Whisper STT -> 11-class      │
│   extraction -> Evidence graph -> Temporal FSM -> Brief.│
│ • Metrics: Execution success, processing latency,       │
│   absence of crashes, database persistence.            │
│ • Epistemic Scope: System Reliability & Usability.     │
└────────────────────────────────────────────────────────┘

                           VS

┌────────────────────────────────────────────────────────┐
│        2. CONTROLLED RESEARCH BENCHMARK EVALUATION      │
├────────────────────────────────────────────────────────┤
│ • Objective: Evaluate model accuracy, precision,       │
│   recall, and component attribution scientifically.    │
│ • Input: Curated meeting corpus in defined TEST split. │
│ • Prerequisite: Verified human ground-truth reference  │
│   annotations with exact evidence anchors.              │
│ • Metrics: Micro/Macro F1, Owner/Deadline accuracy,    │
│   Evidence Coverage (%), Unsupported Claim Rate (%).    │
│ • Epistemic Scope: Scientific Hypothesis & Attribution.│
└────────────────────────────────────────────────────────┘
```

---

## 2. Why a Real Meeting is NOT Automatically a Benchmark

1. **Absence of Human Ground-Truth**: When a user uploads a new meeting, the ground-truth set of all true decisions and actions is unknown. System outputs cannot be evaluated for Precision/Recall without verified human annotations.
2. **Prevention of Metric Fabrication**: The UI and backend strictly display `ground_truth_status: "NOT_ANNOTATED"` for user uploads. We never manufacture mock benchmark scores (e.g. "98% accuracy") on unannotated user files.
3. **Partition Integrity**: User upload meetings remain isolated in `User Mode` (`dataset_tag: "User Upload"`) and are never merged into `Research Benchmark` splits unless formally consented, anonymized, and annotated following the research protocol.

---

## 3. Methodological Rules for Publication & Demonstrations

- When presenting system capabilities, always clarify:
  - *"The live audio demo proves the production reliability and pipeline execution."*
  - *"The quantitative F1 and ablation metrics are derived from the frozen, human-annotated research benchmark."*
- Never conflate a single successful live run with a statistical proof of general accuracy.
