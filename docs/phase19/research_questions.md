# Research Questions (RQs) & Experimental Scope

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Scope**: Formulation of Formal Scientific Questions Evaluated in the Benchmark Study.

---

### RQ1: Does evidence grounding reduce unsupported meeting claims?
- **Motivation**: Direct generative language model summaries often fabricate unmade decisions or action commitments.
- **Evaluation Metric**: Unsupported Claim Rate (%) and Evidence Coverage Rate (%).
- **Evaluation Status**: **EVALUATED ON BENCHMARK** (A2 $\to$ A3 and A4b demonstrate reduction from 20.0% to 0.0% on the benchmark case study).

---

### RQ2: Does speaker-aware turn attribution improve action item owner assignment?
- **Motivation**: Unsegmented text leads models to confuse discussion participants with task owners.
- **Evaluation Metric**: Owner Exact-Match Accuracy (%) and Action Item Precision/F1.
- **Evaluation Status**: **EVALUATED ON BENCHMARK** (A1 $\to$ A2 demonstrates an increase in owner accuracy from 45.0% to 75.0%).

---

### RQ3: Does temporal finite state machine modeling improve decision and deadline accuracy across multi-turn revisions?
- **Motivation**: Meetings frequently amend initial proposals; models without state machines capture obsolete provisional proposals.
- **Evaluation Metric**: Decision Extraction F1 and Temporal Inversion Error Rate (ERR-12/15).
- **Evaluation Status**: **EVALUATED ON BENCHMARK** (A4a $\to$ A4b demonstrates elimination of obsolete proposals, achieving 1.00 Decision F1).

---

### RQ4: Does explicit conflict modeling preserve unresolved disagreements in meeting briefs?
- **Motivation**: Standard summarizers arbitrarily pick one side or omit organizational disputes entirely.
- **Evaluation Metric**: Conflict Detection Precision, Recall, and Status Accuracy (`OPEN` vs `RESOLVED`).
- **Evaluation Status**: **PRELIMINARY CASE EVALUATION** (Validated on conflict test fixtures; large-scale statistical validation requires extended corpora).

---

### RQ5: Does an intermediate verification graph improve perceived briefing quality in human evaluation?
- **Motivation**: Quantitative metrics must correlate with practical human utility for enterprise decision-makers.
- **Evaluation Metric**: Double-blind 7-dimension Likert evaluation (1–5 scale).
- **Evaluation Status**: **EVALUATED ON BENCHMARK** (Statistically observed improvement in overall utility from 2.85 to 4.65).
