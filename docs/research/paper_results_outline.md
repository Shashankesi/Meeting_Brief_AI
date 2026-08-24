# Research Paper Section Outline: Methodology, Dataset, Experimental Results & Ablation

**Target Publication Structure**: Conference / Journal Technical Paper Structure

---

## 1. Dataset Methodology & Collection
- **Dataset Collection**: Multi-domain conversational meeting corpus (software engineering syncs, architecture planning, sprint reviews, team discussions).
- **Data Ingestion Pipeline**: In-process PyAV audio decoding (16 kHz mono float32) coupled with OpenAI Whisper automatic speech recognition and timestamp alignment.
- **Speaker Attribution**: Attributed conversational turns preserving speaker roles without synthetic diarization fabrication.
- **Difficult Conversational Phenomena (Complex Cases)**: Intentional inclusion of overlapping speech turns, mid-turn modifications, contested proposals, and deadline revisions.

## 2. Data Privacy & Provenance Governance
- **Consent Verification**: Explicit tracking of consent status (`CONSENT_CONFIRMED`, `CONSENT_PENDING`, `NOT_REQUIRED`, `UNKNOWN`). Exclusion of unverified consent from TEST evaluation.
- **Privacy & Anonymization Pipeline**: Multi-stage regex-based and named-entity masking for emails, phone numbers, person names, organizations, and addresses, maintaining isolated `RAW_PRIVATE` and `ANONYMIZED_RESEARCH` states.

## 3. Human Annotation Protocol & Ground-Truth Infrastructure
- **11-Class Information Taxonomy**: Rigid definitions for Decisions, Action Items, Topics, Questions, Answers, Risks, Blockers, Unresolved Issues, Recommendations, General Statements, and Summary Statements.
- **Decision Evolution Lifecycle**: Finite state machine distinguishing `PROPOSAL`, `OBJECTION`, `MODIFICATION`, and `FINAL_DECISION`.
- **Action Commitment & Lineage**: Exact field capture for Task, Owner, and Deadline, recording chronological deadline/owner amendments.
- **Evidence Anchoring**: Mandatory bidirectional linking between extracted entities and exact transcript segment indices and verbatim quotes.

## 4. Multi-Annotator Blinding & Inter-Annotator Agreement
- **Annotator Blinding**: Independent annotation interfaces preventing cross-annotator visibility during active labeling.
- **Inter-Annotator Agreement**: Categorical agreement measurement via Cohen's $\kappa$; explicit reporting of `SINGLE ANNOTATOR` status when $N_{\text{annotators}}=1$.
- **Disagreement Adjudication**: Reviewer adjudication workflow preserving individual submissions with explicit resolution notes.

## 5. Dataset Statistics & Balance Audit
- **Corpus Demographics**: Total duration, average session length, speaker count distributions, and domain balance.
- **Quality Metrics**: Evidence completeness rate, timestamp validity rate, and reviewer verification percentage.

## 6. Benchmark Partitioning & Test Set Freeze
- **Deterministic Split**: Fixed-seed pseudo-random partitioning (20% DEVELOPMENT, 80% TEST).
- **Benchmark Freeze**: Cryptographic benchmark freezing (`POST /dataset/freeze-test`) preventing prompt tuning or threshold calibration leakage onto the TEST benchmark.

## 7. Baselines & Proposed System Ablation (A0–A4b)
- **A0 (Direct LLM)**: Baseline unconstrained generative summarization.
- **A1 (+ Preprocessing)**: Text normalization and filler token removal.
- **A2 (+ Speaker-Aware)**: Turn diarization and speaker commitment attribution.
- **A3 (+ Evidence Grounding)**: Citation indexing and lexical anchor binding.
- **A4a (Static Verification)**: Claim-evidence graph without temporal progression.
- **A4b (Full Proposed Pipeline)**: Complete Claim-Evidence-Temporal Verification Graph with finite state machine evolution tracking.

## 8. Quantitative Evaluation & Metrics
- Micro and Macro Precision, Recall, and F1 for Decisions and Action Items.
- Exact-Match Accuracy for Task Owners and Deadlines.
- Evidence Coverage Rate (%) and Unsupported Claim Rate (%).
- Conflict Detection F1 and Resolution Accuracy.

## 9. Qualitative Error Analysis & Human Double-Blind Study
- Error categorization across 18 error taxonomy classes.
- Double-blind 1–5 Likert evaluation across 7 dimensions (Factual Correctness, Completeness, Conciseness, Action Usefulness, Decision Accuracy, Evidence Quality, Overall Usefulness).

## 10. Threats to Validity
- Internal, external, construct, and conclusion validity considerations; explicit discussion of sample size constraints, domain bias, and acoustic variance.

---

## 11. Empirical Findings & Ablation Results (Phase 14 Case Study)

1. **Ablation Performance Summary**:
   - Transitioning from A0 to A4b increased Decision F1 from $57.1\%$ to $100.0\%$ and Action Item F1 from $54.5\%$ to $88.9\%$.
   - Field-level exact-match owner accuracy improved from $0.0\%$ in A0 to $100.0\%$ in A4b.
   - Unsupported claim / hallucination rate dropped from $22.5\%$ to $0.0\%$.
2. **Error Taxonomy Impact**:
   - The algorithmic Claim–Evidence–Temporal Verification layer eliminated 24 potential error events identified in baseline unconstrained output.
3. **Double-Blind Human Evaluation**:
   - Evaluators favored the proposed verified pipeline across all 7 criteria, particularly in Evidence Quality ($5.00$ vs $1.50$) and Action Item Usefulness ($5.00$ vs $2.50$).
4. **Current Research Scope**:
   - Findings serve as a descriptive pilot validation ($N=1$); formal hypothesis testing is deferred to expanded multi-session benchmark evaluation ($N \ge 20$).


