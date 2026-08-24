# Phase 10 Experimental Telemetry & Research Protocol

## 1. Experimental Configurations
The ablation suite assesses the incremental contribution of each component:

| Experiment Code | Pipeline Configuration | Focus |
| :--- | :--- | :--- |
| **A0** | `direct_llm` | Monolithic prompt directly generating summary from raw transcript. |
| **A1** | `+ preprocessing` | Ingestion with PyAV transcoding & non-destructive text cleaning. |
| **A2** | `+ speaker_aware` | Turn-level speaker diarization and participant attribution. |
| **A3** | `+ evidence_grounding` | Structured 11-category classification with segment quote links. |
| **A4** | `full_proposed_pipeline` | Complete Claim–Evidence–Temporal Verification Graph, Decision Evolution, Action History, and Conflict Resolution. |

---

## 2. Research Metrics Evaluated
1. **Decision Evolution Accuracy**: Percentage of correct final decisions derived from multi-turn deliberations.
2. **Deadline Amendment Resolution Rate**: Accuracy in identifying updated vs original target deadlines.
3. **Owner Disambiguation Accuracy**: Rate of resolved owner consensus without hallucinated assignments.
4. **Evidence Coverage Rate**: Percentage of executive summary claims linked to verified supporting transcript turns.
5. **Unsupported Claim Rate**: Percentage of output statements lacking grounded evidence (hallucination rate).
