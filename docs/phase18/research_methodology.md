# Research Methodology & Experimental Protocol

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Research Topic**: Controlled Evaluation of Evidence-Grounded Meeting Summarization and Temporal Claim Verification.

---

## 1. Research Problem & Objective
Standard conversational NLP models produce fluent meeting summaries but suffer from hallucinations, task owner misattributions, deadline inversions, and silent conflict omission. The objective of this research is to evaluate whether a structured **Claim–Evidence–Temporal Verification Graph** significantly improves extraction accuracy, eliminates unsupported claims, and accurately reflects multi-turn conversational dynamics.

---

## 2. Benchmark Corpus & Dataset Partitioning
- **Corpus Composition**: Multi-speaker technical meeting transcripts with dialogue turns, speaker attribution, and timestamp intervals.
- **Controlled Dataset Split**:
  - **DEVELOPMENT Split (20%)**: Used for prompt calibration and heuristic pattern development.
  - **TEST Split (80%)**: Held-out benchmark frozen with cryptographic hashes (`POST /dataset/freeze-test`) to prevent data leakage or overfitting.

---

## 3. Human Annotation & Ground-Truth Protocol
- **Taxonomy Framework**: 11 distinct classes (Decisions, Action Items, Topics, Questions, Answers, Risks, Blockers, Unresolved Issues, Recommendations, General Statements, Summary Statements).
- **Mandatory Fields**:
  - **Decisions**: Decision text, speaker, timestamp interval, verbatim evidence quote, segment indices.
  - **Action Items**: Task, Owner (defaults to `"Not specified"` if unmentioned), Deadline (defaults to `"Not specified"` if unmentioned), Priority, Status, evidence quote.
- **Annotator Blinding & Adjudication**: Independent blind labeling. Inter-annotator agreement measured using Cohen's $\kappa$. Disagreements resolved by lead reviewer with persisted adjudication records.

---

## 4. Experimental Ablation Configurations (A0–A4b)
1. **A0 (Direct Baseline)**: Unconstrained direct prompting of the language model without pre-processing or evidence anchoring.
2. **A1 (+ Preprocessing)**: Ingestion text normalization, filler word filtering, timestamp parsing.
3. **A2 (+ Speaker-Aware)**: Structured turn attribution mapping speakers to dialogue utterances.
4. **A3 (+ Evidence Grounding)**: Citation indexing and lexical anchor binding (similarity threshold $\ge 0.35$).
5. **A4a (Static Verification Graph)**: Bipartite claim-evidence graph without temporal state progression.
6. **A4b (Full Proposed Pipeline)**: Complete Claim–Evidence–Temporal Verification Graph with FSM evolution tracking and conflict detection.

---

## 5. Quantitative Evaluation Metrics
- **Extraction Precision, Recall, and F1**: Micro- and macro-averaged for Decisions and Action Items against ground-truth annotations.
- **Attribute Accuracy**: Exact-match accuracy for Action Item Owners and Deadlines.
- **Evidence Coverage Rate (%)**: $\frac{\text{Grounded Claims}}{\text{Total Extracted Claims}} \times 100$.
- **Unsupported Claim Rate (%)**: $\frac{\text{Claims without Verbatim Transcript Support}}{\text{Total Extracted Claims}} \times 100$.
- **Conflict Detection F1 & Resolution Accuracy**: Detection and state categorization (`OPEN` vs `RESOLVED`).

---

## 6. Human Double-Blind Study Protocol
- **Evaluation Design**: Double-blind comparison between baseline (A0) and proposed system (A4b) outputs.
- **Likert Dimensions (1–5 Scale)**:
  1. Factual Correctness
  2. Completeness
  3. Conciseness
  4. Action Item Usefulness
  5. Decision Extraction Accuracy
  6. Evidence Grounding Quality
  7. Overall Meeting Utility

---

## 7. Statistical Safeguards & Integrity Rules
- **Sample Size Integrity**: In small-sample regimes ($N < 30$), results are explicitly designated as **Descriptive Case Studies**.
- **No Overclaiming**: P-values and effect sizes (Cohen's $d$) are computed only where degrees of freedom permit.
- **Frozen Benchmarks**: Modification of test annotations after evaluation is strictly forbidden.
- **Zero Fabrication**: Benchmark metrics reflect executed runs and are never manually adjusted.
