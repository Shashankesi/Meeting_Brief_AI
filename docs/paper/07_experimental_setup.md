# Section 6: Experimental Setup & Ablation Design

## 6.1 Baseline & Ablation Configurations (A0–A4b)
We design a six-stage ablation matrix to systematically evaluate the attribution of each architectural component:
- **A0 (Direct LLM Baseline)**: Raw, unsegmented transcript text fed directly to a generative LLM with a standard summarization prompt.
- **A1 (+ Text Preprocessing)**: Adds disfluency cleaning, filler word filtering, and text normalization.
- **A2 (+ Speaker Awareness)**: Introduces structured speaker turn attribution and timestamp interval indexing.
- **A3 (+ Evidence Grounding)**: Enforces lexical citation matching and unsupported claim filtering ($\theta \ge 0.35$).
- **A4a (Static Claim–Evidence Graph)**: Bipartite graph linking claims to transcript nodes with composite sufficiency scoring ($S_{\text{comp}}$), but without temporal state tracking.
- **A4b (Full Proposed Pipeline)**: Complete Claim–Evidence–Temporal Verification Graph with multi-turn FSM decision evolution and contradiction conflict detection.

---

## 6.2 Experimental Controls & Reproducibility Parameters
- **Deterministic Seed**: Fixed seed ($42$) for dataset partitioning and component execution.
- **Prompt Versioning**: Version-locked prompts (`v1.0.0`) stored in database table `prompt_versions`.
- **Inference Temperature**: Set to $0.0$ for deterministic greedy sampling where LLM providers are utilized.
- **Evidence Overlap Threshold**: Lexical token overlap threshold fixed at $\theta = 0.35$.
- **Experiment Hash Integrity**: Each run generates a cryptographic SHA-256 execution signature based on input segments, configuration flags, and model outputs.

---

## 6.3 Evaluation Metrics
1. **Extraction Accuracy**: Precision, Recall, and F1 for Decisions and Action Items against gold-standard ground truth.
2. **Attribute Accuracy**: Exact-match percentage for Task Owner and Task Deadline.
3. **Evidence Metrics**:
   - **Evidence Coverage Rate (%)**: $\frac{\text{Supported Claims}}{\text{Total Extracted Claims}} \times 100$
   - **Unsupported Claim Rate (%)**: $\frac{\text{Ungrounded Claims}}{\text{Total Extracted Claims}} \times 100$
4. **Human Double-Blind Likert Evaluation**: 7 criteria evaluated on a 1–5 scale (Factual Correctness, Completeness, Conciseness, Action Item Usefulness, Decision Accuracy, Evidence Quality, Overall Meeting Utility).
