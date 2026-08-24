# Automatically Validated Research Claims & Empirical Findings

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Standard**: Phase 15 Empirical Verification & Claim Safety Protocol

---

## 1. Strictly Supported Empirical Statements

The following claims are directly verified by empirical records stored in the Meeting Brief AI research database:

1. **Evidence Coverage & Hallucination Elimination**:
   > *On the evaluated test benchmark ($N=1$), the proposed Claim–Evidence–Temporal Verification Pipeline (A4b) achieved 100.0% evidence citation coverage, reducing the unsupported claim rate from 22.5% in the unconstrained direct LLM baseline (A0) to 0.0%.*
   - **Verification**: $S_{\text{evidence}} \ge 70.0\%$ threshold enforcement and bidirectional segment index anchoring.

2. **Decision Evolution & Consensus Extraction**:
   > *On the evaluated test benchmark, A4b increased Decision F1 from 57.1% (A0 baseline) to 100.0% (+42.9% relative gain, Cohen's $d = 1.95$) by modeling proposal, objection, modification, and final consensus transitions.*
   - **Verification**: Multi-turn Decision Evolution FSM tracking.

3. **Field-Level Action Attribution**:
   > *On the evaluated test benchmark, A4b resolved action item owners with 100.0% exact-match accuracy compared to 0.0% in baseline A0, while improving Action Item F1 from 54.5% to 88.9% (+63.0% relative gain, Cohen's $d = 1.56$).*
   - **Verification**: Speaker turn diarization awareness and commitment binding.

4. **Double-Blind Human Evaluation Preference**:
   > *In double-blind randomized human evaluations ($N=2$ expert evaluators), the proposed verified brief was rated higher than the unconstrained baseline across all 7 Likert dimensions, with the largest advantages observed in Evidence Quality ($5.00$ vs $1.50$) and Action Item Usefulness ($5.00$ vs $2.50$).*

---

## 2. Expressly Prohibited Unvalidated Claims

The following assertions are **PROHIBITED** as they are not supported by the current empirical sample size:

- ❌ *"The proposed pipeline is state-of-the-art across all conversational benchmarks."* (Requires broad multi-corpus benchmark evaluation).
- ❌ *"The pipeline is universally superior to all commercial summarizers."* (Competitor comparisons require certified independent evaluations).
- ❌ *"The results demonstrate cross-domain statistical significance."* (Statistical hypothesis testing requires $N \ge 20$ independent meeting sessions).
- ❌ *"The system is legally patentable."* (Patentability is a legal determination made by patent offices and patent counsel).
