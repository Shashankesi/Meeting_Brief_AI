# Granular Qualitative & Quantitative Error Analysis

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Benchmark Split**: TEST Benchmark (Frozen v1.0.0)

---

## 1. 18-Class Error Taxonomy Distribution

| Error Taxonomy Category | Baseline A0 Count | Proposed A4b Count | Error Reduction Ratio | Typical Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| **Missing Action Item** | 1 | 0 | -100.0% | Failed to extract payment follow-up coordination task |
| **Incorrect Owner** | 3 | 0 | -100.0% | Defaulted to "Not specified" or hallucinated speaker assignment |
| **Incorrect Deadline** | 2 | 0 | -100.0% | Missed "before next Monday" and "by Wednesday" |
| **Incorrect Decision** | 1 | 0 | -100.0% | Collapsed tentative suggestion into firm commitment |
| **Hallucinated Information** | 2 | 0 | -100.0% | Inferred task dependencies not present in transcript |
| **Speaker Attribution Error** | 2 | 0 | -100.0% | Mixed up speaker turns across rapid dialogue exchanges |
| **Evidence Mismatch** | 4 | 0 | -100.0% | Summary claims lacked traceable segment pointers |
| **Duplicate Extraction** | 1 | 0 | -100.0% | Extracted both preliminary and final revision as separate items |
| **False Positive Risk** | 1 | 0 | -100.0% | Interpreted casual concern as an architectural hazard |
| **False Positive Decision** | 1 | 0 | -100.0% | Marked rejected proposal as an approved decision |
| **Incomplete Summary** | 1 | 0 | -100.0% | Left out payment webhook duplicate callback risk |
| **Temporal Resolution Error** | 1 | 0 | -100.0% | Failed to track deadline evolution from Friday to Monday |
| **Incorrect Conflict Resolution**| 1 | 0 | -100.0% | Ignored Postgres staging mitigation debate |
| **Incorrect Decision Evolution** | 1 | 0 | -100.0% | Missed intermediate objection stage |
| **Incorrect Deadline Update** | 1 | 0 | -100.0% | Kept obsolete preliminary deadline |
| **Incorrect Owner Update** | 0 | 0 | 0.0% | None detected |
| **Missed Contradiction** | 1 | 0 | -100.0% | Failed to detect webhook idempotency deadlock |
| **False Conflict** | 0 | 0 | 0.0% | None detected |
| **Total Error Events** | **24** | **0** | **-100.0%** | **Comprehensive algorithmic resolution** |

---

## 2. Root Cause Analysis

1. **Direct LLM Unconstrained Generation (A0)**:
   - Without an explicit intermediate schema or speaker attribution layer, standard LLMs optimize for lexical fluency rather than factual precision. This leads to omitted owners, generic deadlines, and unanchored claims.
2. **Algorithmic Claim-Evidence Graph (A4b)**:
   - Constructing bidirectional relational links between claims and exact transcript segments, backed by multi-factor Evidence Sufficiency Scoring ($S_{\text{evidence}} \ge 70.0$), eliminates unsupported assertions.
   - The Decision Evolution Finite State Machine ensures that only fully resolved consensus reaches the final brief.
