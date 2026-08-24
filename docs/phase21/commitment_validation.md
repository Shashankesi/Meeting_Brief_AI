# Phase 21: Semantic Commitment Validation Architecture

## Overview
The Semantic Commitment Validation layer addresses a fundamental failure mode in LLM-based and heuristic meeting intelligence systems: the conflation of conversational first-person future phrasing (e.g., *"I'll type this in here"*, *"I was going to mention..."*, *"I will be hoping to celebrate him later"*) with binding operational commitments.

---

## 1. Multi-Factor Actionability Formulation

Every candidate action item extracted from transcript turns is evaluated across seven positive commitment dimensions and penalised across ten conversational noise dimensions:

$$\text{Score}(a) = \sum w_i \cdot \text{PositiveFactor}_i - \sum \lambda_j \cdot \text{NegativePenalty}_j$$

### Positive Dimensions
1. **Commitment Signal** ($w=0.35$): Matches explicit future commitment verbs (*"I will deliver"*, *"taking ownership of"*, *"will coordinate"*).
2. **Task Presence** ($w=0.30$): Contains concrete operational action verbs (*"prepare"*, *"deploy"*, *"refactor"*, *"benchmark"*, *"configure"*).
3. **Responsible Actor** ($w=0.20$): Explicitly identifies speaker or named individual without hallucinating unmentioned persons.
4. **Deadline Signal** ($w=0.15$): Contains unambiguous temporal deadlines (*"by Friday"*, *"before release"*, *"tomorrow"*).
5. **Contextual Confirmation** ($w=0.05$): Surrounding conversation turns (±2–3 window) demonstrate consensus or confirmation.

### Negative Penalty Filters
- **Meta-Commentary / Narration**: In-meeting actions (*"I'll type this in here"*, *"I will move on"*, *"I'll share my screen"*) $\rightarrow$ `REJECTED_META_COMMENTARY`.
- **Social / Personal Statements**: Non-operational personal statements (*"hoping to celebrate him later"*, *"grab coffee"*) $\rightarrow$ `REJECTED_CONVERSATIONAL`.
- **Questions**: Inquiry phrasing (*"Should we migrate?"*) $\rightarrow$ `REJECTED_QUESTION`.
- **Hypotheticals**: Speculative exploration (*"What if we..."*, *"Hypothetically..."*) $\rightarrow$ `REJECTED_HYPOTHETICAL`.
- **Exploratory Suggestions**: Weak recommendations (*"We should consider..."*) $\rightarrow$ `REJECTED_SUGGESTION`.
- **Past Intentions**: Discarded plans (*"I was going to..."*) $\rightarrow$ `REJECTED_CONVERSATIONAL`.

---

## 2. Action Item State Machine

```
Candidate Action Item
        │
        ├── Negative Filter Match? ──► [REJECTED_CONVERSATIONAL / REJECTED_META_COMMENTARY / etc.]
        │                              (Stored in 'Filtered from Final Brief' Section)
        │
        ├── Score >= 0.70 & Has Task ─► [VERIFIED_ACTION]
        │                              (Included in Verified Action Items Section)
        │
        ├── 0.50 <= Score < 0.70 ─────► [LIKELY_ACTION]
        │                              (Included in Verified Action Items Section)
        │
        └── 0.35 <= Score < 0.50 ─────► [NEEDS_REVIEW]
                                       (Held in Collapsible Human Review Section)
```

---

## 3. Strict Decision Validation

Decisions require verifiable agreement, approval, or consensus:
- **Verified Indicators**: *"we agreed to"*, *"we decided to"*, *"approved the plan"*, *"settled on using"*.
- **Rejected Indicators**: *"I think PostgreSQL is better"* (Opinion $\rightarrow$ `REJECTED_DISCUSSION`), *"Should we migrate?"* (Question $\rightarrow$ `REJECTED_QUESTION`).

---

## 4. Explainable Rejection Explanations

Each candidate stores a human-readable `validation_reason` enabling transparent auditability in both the research studio and user interface.
