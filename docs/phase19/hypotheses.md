# Formal Scientific Hypotheses & Operational Variables

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Scope**: Statistical Hypothesis Formulation for Benchmark Evaluation.

---

## Hypothesis Set 1: Factual Hallucination Mitigation (RQ1)
- **Null Hypothesis ($H_{0,1}$)**: Binding candidate claims to verbatim transcript turns via lexical similarity thresholding does not significantly reduce the unsupported claim rate compared to unconstrained generative baselines.
- **Alternative Hypothesis ($H_{1,1}$)**: Binding candidate claims to verbatim transcript turns via lexical similarity thresholding significantly reduces the unsupported claim rate.
- **Independent Variable**: Evidence grounding constraint ($\theta \ge 0.35$).
- **Dependent Variable**: Unsupported Claim Rate (%).
- **Current Status**: **Observed Benchmark Evidence Supports $H_{1,1}$** (Unsupported rate drops from 20.0% to 0.0% on benchmark case study).

---

## Hypothesis Set 2: Task Owner Attribution (RQ2)
- **Null Hypothesis ($H_{0,2}$)**: Preprocessing dialogue into speaker-attributed turns does not improve exact-match owner attribution accuracy for action items compared to raw text inputs.
- **Alternative Hypothesis ($H_{1,2}$)**: Preprocessing dialogue into speaker-attributed turns improves exact-match owner attribution accuracy.
- **Independent Variable**: Speaker turn segmentation layer.
- **Dependent Variable**: Action Item Owner Exact-Match Accuracy (%).
- **Current Status**: **Observed Benchmark Evidence Supports $H_{1,2}$** (Owner accuracy increases from 40.0% in A0 to 75.0% in A2 and 83.3% in A4b).

---

## Hypothesis Set 3: Temporal Decision Evolution (RQ3)
- **Null Hypothesis ($H_{0,3}$)**: Modeling conversational decision lifecycles with an FSM does not reduce temporal inversion errors or improve Decision F1 compared to static extraction.
- **Alternative Hypothesis ($H_{1,3}$)**: Modeling conversational decision lifecycles with an FSM reduces temporal inversion errors and improves Decision F1.
- **Independent Variable**: Multi-turn FSM lifecycle tracking (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`).
- **Dependent Variable**: Decision Extraction F1 Score.
- **Current Status**: **Observed Benchmark Evidence Supports $H_{1,3}$** (Decision F1 improves from 0.571 in A0 and 0.909 in A4a to 1.000 in A4b).

---

## Hypothesis Set 4: Human-Assessed Utility (RQ5)
- **Null Hypothesis ($H_{0,4}$)**: Briefs generated via the Claim–Evidence–Temporal Verification Graph do not receive higher Likert utility ratings in double-blind human evaluation than unconstrained generative summaries.
- **Alternative Hypothesis ($H_{1,4}$)**: Briefs generated via the Claim–Evidence–Temporal Verification Graph receive higher Likert utility ratings.
- **Independent Variable**: Verification pipeline architecture (A0 vs A4b).
- **Dependent Variable**: 7-dimension Likert score (1–5 scale).
- **Current Status**: **Observed Benchmark Evidence Supports $H_{1,4}$** (Mean overall utility increases from 2.85 to 4.65).
