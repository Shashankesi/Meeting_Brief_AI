# Potential Invention Technical Disclosure

**Title**: Claim–Evidence–Temporal Verification Mechanism for Verifiable Audio Meeting Summarization and Evolution Tracking
**Status**: Pre-Filing Technical Disclosure & Prior-Art Review Document

---

## 1. Abstract
A system and computer-implemented method for verifiable multi-speaker audio meeting analysis is disclosed. The system extracts structured claims according to a strict 11-category taxonomy, constructs a relational Claim–Evidence Graph linking claims to exact timestamped transcript segments, tracks the chronological evolution of decisions through explicit lifecycle stages (Proposal, Objection, Mitigation, Consensus, Final Decision), resolves action item amendments, and detects decision, owner, and deadline conflicts. A deterministic Evidence Sufficiency Score (0–100) combines semantic, lexical, speaker, temporal, and entity consistency factors without relying on unexplainable black-box confidence estimates.

---

## 2. Distinction from Generic LLM Summarization
Unlike conventional LLM summarization systems that treat conversational transcripts as static monolithic prompts:
1. **Explainable Traceability**: Every summary assertion is mapped to an explicit database edge with exact start/end timestamps and speaker attribution.
2. **Chronological Decision Tracking**: Multi-turn debates on an issue are collapsed into a single coherent decision with explicit record of objections and compromises.
3. **Transparent Conflict Management**: Unresolved discrepancies (competing owners, disputed deadlines) are explicitly exposed rather than silently hallucinated.
4. **Deterministic Evaluation**: Evidence sufficiency is computed algorithmically via verifiable factors rather than stochastic model self-assessment.

---
*Note: Patentability and prior-art novelty must be evaluated through IP counsel.*
