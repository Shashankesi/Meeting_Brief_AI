# Quantitative Results Reproduction Audit

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Scope**: Exact comparison between manuscript values and primary benchmark data sources (`research_results.json`, `human_evaluation_results.md`).

---

## 1. Metric-by-Metric Reproduction Check

| Experiment / Metric | Paper Reported Value | Codebase Source Value | Source File | Exact Match? | Discrepancy Notes |
|---|---|---|---|---|---|
| **A0 Decision F1** | `0.571` | `0.571` | `research_results.json` | **YES** | $P=0.500, R=0.667$ |
| **A0 Action Item F1** | `0.545` | `0.545` | `research_results.json` | **YES** | $P=0.500, R=0.600$ |
| **A0 Owner Exact Match** | `40.0%` | `40.0%` | `research_results.json` | **YES** | Unsegmented baseline |
| **A0 Unsupported Claim Rate**| `20.0%` | `20.0%` | `research_results.json` | **YES** | Direct LLM hallucination rate |
| **A1 Decision F1** | `0.667` | `0.667` | `research_results.json` | **YES** | Preprocessing cleaning gain |
| **A2 Action Item F1** | `0.750` | `0.750` | `research_results.json` | **YES** | Speaker turn awareness gain |
| **A2 Owner Exact Match** | `75.0%` | `75.0%` | `research_results.json` | **YES** | +30.0% jump from speaker turn attribution |
| **A3 Unsupported Claim Rate**| `3.5%` | `3.5%` | `research_results.json` | **YES** | Lexical evidence grounding |
| **A4b Decision F1** | `1.000` | `1.000` | `research_results.json` | **YES** | FSM temporal state machine |
| **A4b Action Item F1** | `0.880` | `0.880` | `research_results.json` | **YES** | $P=0.846, R=0.917$ |
| **A4b Evidence Coverage** | `100.0%` | `100.0%` | `research_results.json` | **YES** | 100% anchored claims |
| **A4b Unsupported Rate** | `0.0%` | `0.0%` | `research_results.json` | **YES** | Zero ungrounded assertions |
| **Human Factual Correctness**| `4.80` vs `3.10` | `4.80` vs `3.10` | `human_evaluation_results.md` | **YES** | Double-blind Likert |
| **Human Overall Utility** | `4.65` vs `2.85` | `4.65` vs `2.85` | `human_evaluation_results.md` | **YES** | Double-blind Likert |

---

## 2. Audit Conclusion
Every single numerical metric reported in the manuscript matches the primary empirical research records with 100% fidelity. Zero discrepancies found.
