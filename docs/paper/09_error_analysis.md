# Section 8: Qualitative Error Analysis & Failure Taxonomy

To evaluate system failure boundaries, we systematically analyzed errors across 18 taxonomy categories:

```
                          [ ERROR REDUCTION PROFILE: A0 vs A4b ]

   Hallucinated Claims (ERR-05)   [████████████████] 20.0% (A0) -> 0.0% (A4b)
   Owner Misattribution (ERR-02)  [████████████████████████] 60.0% (A0) -> 16.7% (A4b)
   Temporal Inversion (ERR-12)    [██████████████████████████████] 100% (A0) -> 0.0% (A4b)
   Evidence Mismatch (ERR-07)     [████████████████] 60.0% (A0) -> 0.0% (A4b)
```

---

## 8.1 18-Class Failure Taxonomy

| Error Code | Error Category | Description & Cause | Mitigation in Proposed System (A4b) | Remaining Limitation |
|---|---|---|---|---|
| **ERR-01** | Missing Action Item | True commitment omitted due to colloquial phrasing | 11-class multi-pattern action detector | Highly implicit commitments may be missed |
| **ERR-02** | Incorrect Owner | Task attributed to discussion participant | Speaker turn alignment + pronoun attribution | Ambiguous third-person delegation |
| **ERR-03** | Incorrect Deadline | Temporal date incorrectly parsed | Explicit regex date parser + temporal FSM | Relative expressions (*"next cycle"*) |
| **ERR-04** | Incorrect Decision | Non-binding discussion classified as decision | Negative decision filters | Sarcastic or rhetorical consensus |
| **ERR-05** | Hallucinated Information | Extracted claim not in transcript | Lexical evidence grounding ($\theta \ge 0.35$) | Extreme paraphrasing by speaker |
| **ERR-06** | Speaker Attribution Error | Turn assigned to incorrect participant | Acoustic segment alignment | Simultaneous cross-talk speech |
| **ERR-07** | Evidence Mismatch | Cited turn does not support claim | Multi-factor sufficiency score ($S_{\text{comp}}$) | Partial semantic overlap |
| **ERR-08** | Duplicate Extraction | Identical item extracted multiple times | Token overlap deduplication filter | Divergent wording of same task |
| **ERR-09** | False Positive Risk | Routine remark marked as critical risk | Risk keyword filter rejecting greetings | Nuanced architectural trade-offs |
| **ERR-10** | False Positive Decision | Tentative suggestion marked as decision | Rejection of *"might consider"*, *"what if"* | Implicit team nods/silence |
| **ERR-11** | Incomplete Summary | Summary card omits major discussion topic | Multi-topic clustering covering all turns | Highly fragmented conversations |
| **ERR-12** | Temporal Resolution Error | Obsolete early proposal retained over later consensus | Multi-turn FSM state tracking | Non-linear conversational tangents |
| **ERR-13** | Incorrect Conflict Resolution | Unresolved dispute marked resolved | Consensus utterance detector required | Implicit offline consensus |
| **ERR-14** | Incorrect Decision Evolution | Sequence of decision edits misordered | Monotonic timestamp sorting | Out-of-order conversational recaps |
| **ERR-15** | Incorrect Deadline Update | Initial deadline shown instead of revision | Action evolution state machine | Complex multi-stage project phases |
| **ERR-16** | Incorrect Owner Update | Initial tentative assignee retained | Multi-speaker commitment arbitration | Delegated sub-task ownership |
| **ERR-17** | Missed Contradiction | Conflicting statements unflagged | Pairwise contradiction matcher | Subtly divergent technical assumptions |
| **ERR-18** | False Conflict | Constructive debate marked as blocker | Resolution pattern verification | Protracted polite debates |

---

## 8.2 Representative Failure Case Studies
1. **The Overridden Deadline (ERR-12 / ERR-15)**: When an engineer initially proposed a Friday release but the team amended the date to Monday morning after discussing on-call coverage, baseline A0 extracted the obsolete Friday commitment. Proposed A4b accurately traced the FSM transition sequence (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`) and committed only the finalized Monday deadline.
2. **The Passive Recommendation (ERR-10)**: An architect remarked *"We might look into Redis caching if latency increases"*. A0 generated a binding decision to deploy Redis, whereas A4b's negative heuristic correctly categorized it as a non-binding recommendation.
3. **Contested Ownership (ERR-02 / ERR-17)**: When two team leads both asserted ownership of API security, A4b flagged an `OPEN` conflict object in the executive brief rather than arbitrarily assigning ownership to one speaker.
