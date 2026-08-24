# Conceptual Technical Claim Elements (Not Legal Patent Language)

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Verification Graph  
**Disclaimer**: *The following structures represent conceptual technical descriptions of implemented algorithmic components for technical and IP-cell review. This document does NOT constitute formal legal patent claim drafting or legal advice.*

---

## 1. Independent Method Concept (Claim Concept 1)

A computer-implemented method for generating an evidence-grounded meeting brief from multi-party conversational audio, comprising:
1. **Receiving a Meeting Transcript**: Ingesting a speaker-attributed transcript comprising a chronological sequence of turn segments, speaker identifications, and timestamp intervals;
2. **Extracting Structured Atomic Claims**: Deconstructing the transcript turns into structured claim elements comprising decision assertions, action item tasks, task owners, and task deadlines;
3. **Constructing a Claim–Evidence Graph**: Establishing bidirectional graph edges linking each structured claim element to one or more specific transcript turn segments and verbatim quotes;
4. **Tracking Conversational Claim Evolution**: Applying a finite state machine across chronological turns to determine transition states of decision claims across proposal, objection, modification, and final consensus;
5. **Detecting Conversational Conflicts**: Identifying conflicting assertions between participants regarding mutually exclusive decisions, owners, or deadlines, and determining whether each conflict is resolved by subsequent consensus;
6. **Calculating Multi-Factor Evidence Sufficiency**: Computing an evidence sufficiency score for each claim based on semantic similarity, lexical overlap, speaker consistency, temporal consistency, entity match, and commitment strength;
7. **Verifying Claims Against Threshold**: Filtering or flagging claims failing an evidence sufficiency threshold; and
8. **Synthesizing a Verified Meeting Brief**: Synthesizing a structured meeting brief containing verified decisions, attributed action items, tracked conflicts, and verifiable transcript citation pointers.

---

## 2. Independent System Concept (Claim Concept 2)

A computing system for evidence-grounded meeting brief synthesis, comprising:
- One or more processors; and
- One or more non-transitory computer-readable memory devices storing instructions that, when executed by the one or more processors, cause the system to implement:
  - An **Audio Ingestion & ASR Diarization Module** configured to generate speaker-attributed transcript segments;
  - A **Claim–Evidence–Temporal Verification Graph Engine** configured to construct relational nodes between claims and transcript segments, track multi-turn decision states via a finite state machine, detect architectural and commitment conflicts, and compute multi-factor evidence sufficiency scores; and
  - A **Verified Brief Synthesis Engine** configured to synthesize structured, auditable meeting briefs linked to verbatim transcript timestamps.

---

## 3. Dependent Claim Concepts (Sub-Combinations)

- **Claim Concept 3 (Multi-Factor Scoring)**: The method of Concept 1, wherein calculating evidence sufficiency comprises weighting semantic similarity, lexical overlap, speaker role consistency, temporal sequence consistency, entity exact match, and linguistic commitment markers.
- **Claim Concept 4 (FSM State Lifecycle)**: The method of Concept 1, wherein the finite state machine transitions from `PROPOSAL` to `OBJECTION`, `MODIFICATION`, and `FINAL_DECISION` based on subsequent speaker turns.
- **Claim Concept 5 (Action Lineage Tracking)**: The method of Concept 1, further comprising tracking chronological amendments to an action item's owner and deadline across consecutive turns.
- **Claim Concept 6 (Threshold Gating)**: The method of Concept 1, wherein assertions having an evidence sufficiency score below 70.0% are designated as unsupported and excluded from final consensus decisions.
