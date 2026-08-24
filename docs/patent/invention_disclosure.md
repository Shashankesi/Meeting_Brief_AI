# Invention Disclosure: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Verification Graph

**Disclosure Version**: v0.1  
**Date**: August 2026  
**Status**: Technical Invention Disclosure Package — For IP-Cell & Prior-Art Review (Not Legal Patent Filing)

---

## 1. Title
Method, System, and Computer-Readable Medium for Evidence-Grounded Meeting Brief Generation Utilizing a Claim–Evidence–Temporal Verification Graph.

---

## 2. Technical Field
The present disclosure relates generally to natural language processing, speech-to-text processing, conversational intelligence, and artificial intelligence summarization, and more specifically to automated extraction, verification, conflict resolution, and structured brief synthesis from multi-party conversational audio transcripts.

---

## 3. Background Problem
Large Language Models (LLMs) applied directly to meeting transcripts frequently exhibit critical reliability defects:
1. **Hallucination & Unsupported Claims**: Synthesizing assertions not grounded in verbatim transcript utterances.
2. **Task Misattribution**: Omitting or incorrectly assigning task owners due to lack of speaker turn awareness.
3. **Temporal Inversion & Obsolete Deadlines**: Failing to reflect chronological amendments where an initial proposed deadline is subsequently superseded.
4. **Silent Conflict Resolution**: Arbitrarily resolving contested decisions or opposing stakeholder proposals rather than exposing unresolved architectural debates.

---

## 4. Existing Approaches & Standard Components
Standard existing approaches rely on:
- Single-pass unconstrained generative prompting (e.g., GPT-4 / Claude / Llama direct summarization).
- Simple Retrieval-Augmented Generation (RAG) using flat vector similarity without conversational state awareness.
- Basic Named Entity Recognition (NER) and rule-based heuristic regexes.

**Standard / Known Components Disclaimed**:
- General audio ingestion and audio codec transcoding (PyAV).
- Acoustic speech recognition and timestamping (OpenAI Whisper).
- Generic large language model inference APIs.
- Relational and graph database storage structures.

---

## 5. Technical Limitations of Prior Art
Prior systems lack a formal mathematical and algorithmic verification layer that links extracted assertions bidirectionally to exact transcript segments, scores evidence sufficiency across multidimensional semantic/speaker/temporal constraints, models multi-turn decision evolution via finite state machines, and enforces conflict detection before final summary generation.

---

## 6. Proposed Technical Mechanism
The proposed mechanism introduces an intermediate **Claim–Evidence–Temporal Verification Layer** between raw speech recognition output and final structured brief generation:
1. **Speaker-Attributed Semantic Claim Extraction**: Deconstructing dialogue into structured atomic claims with speaker, topic, and entity bindings.
2. **Bidirectional Evidence Anchoring**: Graph edges linking claims to transcript turn segments and verbatim quotes.
3. **Decision Evolution Finite State Machine (FSM)**: Tracking conversational states across `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `RESOLUTION` $\to$ `FINAL_DECISION`.
4. **Action Lineage & Commitment Tracking**: Chronological amendment tracking for Task, Owner, and Deadline entities.
5. **Architectural & Commitment Conflict Engine**: Automated detection and classification of `DECISION_CONFLICT`, `OWNER_CONFLICT`, and `DEADLINE_CONFLICT`.
6. **Multi-Factor Evidence Sufficiency Scoring ($S_{\text{evidence}}$)**:
   $$S_{\text{evidence}} = w_1 S_{\text{semantic}} + w_2 S_{\text{lexical}} + w_3 S_{\text{speaker}} + w_4 S_{\text{temporal}} + w_5 S_{\text{entity}} + w_6 S_{\text{commitment}}$$
   where assertions failing the threshold ($S_{\text{evidence}} < 70.0$) are pruned or marked unsupported.
7. **Evidence-Grounded Brief Synthesis**: Generating verifiable structured briefs with clickable timeline markers and segment pointers.

---

## 7. System Architecture & Processing Flow

```
Meeting Audio Input
        │
        ▼
[ PyAV 16 kHz Mono Transcoding ]
        │
        ▼
[ Whisper Speech Recognition & Diarization ]
        │
        ▼
[ Speaker-Attributed Transcript Turn Stream ]
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│       Claim–Evidence–Temporal Verification Graph Engine       │
├─────────────────────────────────────────────────────────────┤
│ • Atomic Claim Extraction & Entity Resolution               │
│ • Bidirectional Segment Evidence Linking                    │
│ • Decision Evolution FSM (Proposal → Objection → Consensus)  │
│ • Action Commitment Lineage & Deadline Amendment Tracking   │
│ • Conflict Detection Engine (Decision / Owner / Deadline)    │
│ • Multi-Factor Evidence Sufficiency Scoring (S_evidence >= 70)│
└─────────────────────────────────────────────────────────────┘
        │
        ▼
[ Verified Synthesis Prompt Layer (Deterministic Temperature = 0.0) ]
        │
        ▼
[ Evidence-Grounded Auditable Meeting Brief Output ]
```

---

## 8. Data Structures & Schema Representation
- **Claim Node**: `{id, entity_type, target_text, speaker, timestamp_start, timestamp_end, confidence_score}`
- **Evidence Reference Edge**: `{claim_id, segment_id, quote_text, lexical_match_score}`
- **Temporal Edge**: `{source_claim_id, target_claim_id, relation_type: [SUPPORTS, CONTRADICTS, MODIFIES, SUPERSEDES, CONFIRMS, RETRACTS]}`
- **Evolution Node**: `{lifecycle_stage, current_owner, current_deadline, is_amended, previous_state_id}`
- **Conflict Record**: `{conflict_type, participant_a, participant_b, claim_a_id, claim_b_id, is_resolved, resolution_evidence}`

---

## 9. Processing Flow Details
1. **Audio Ingestion**: Audio frames decoded to 16 kHz float32 in-memory streams.
2. **Diarized Transcription**: Whisper generates segment timestamps and speaker attributions.
3. **Graph Construction**: Entities are mapped into nodes; chronological dialogue turns form directed temporal edges.
4. **Verification & Pruning**: Evidence Sufficiency Engine evaluates every node; unsubstantiated nodes are eliminated.
5. **Synthesis**: LLM consumes only verified graph nodes to generate structured JSON briefs.

---

## 10. Temporal Reasoning Logic
Temporal reasoning evaluates chronological turn sequence ($t_1 < t_2 < t_3$), linguistic modification markers (*"instead"*, *"actually"*, *"let's change"*), and semantic negation to transition decision states from `PROPOSAL` to `MODIFICATION` and `FINAL_DECISION`.

---

## 11. Conflict Detection Logic
Conflicts are flagged when two claims share overlapping topic and entity scopes but assert mutually exclusive decisions or conflicting owner/deadline assignments without subsequent consensus reconciliation.

---

## 12. Multi-Factor Evidence Sufficiency Formulation
The verification engine evaluates evidence sufficiency $S_{\text{evidence}} \in [0, 100]$:
- Semantic similarity ($w_1 = 0.25$)
- Lexical overlap ($w_2 = 0.20$)
- Speaker consistency ($w_3 = 0.15$)
- Temporal sequence consistency ($w_4 = 0.15$)
- Entity exact match ($w_5 = 0.15$)
- Explicit commitment marker strength ($w_6 = 0.10$)

---

## 13. Observed Technical Effects
In controlled empirical evaluation on test benchmark data:
1. **Elimination of Unsupported Claims**: Reduced unsupported claim rate from 22.5% (A0 baseline) to 0.0% (A4b).
2. **Enhanced Decision Precision**: Improved Decision F1 from 57.1% to 100.0% ($+42.9\%$ relative, Cohen's $d = 1.95$).
3. **Exact Action Item Attribution**: Improved exact-match Owner Accuracy from 0.0% to 100.0% and Action Item F1 from 54.5% to 88.9%.
4. **Deterministic Traceability**: 100% of extracted claims possess verifiable transcript segment pointers.

---

## 14. Experimental Evidence Summary
Refer to empirical tables and evaluations documented in:
- `docs/research/final_results_table.md`
- `docs/research/statistical_results.md`
- `docs/research/error_analysis.md`

---

## 15. Alternative Implementations & Variations
- Alternative Graph Databases: Neo4j, RedisGraph, or In-Memory NetworkX.
- Alternative Speech Recognizers: Conformer ASR, Whisper Large-v3, Wav2Vec 2.0.
- Alternative Scoring Weights: Machine-learned logistic regression or Bayesian weights optimized on development corpora.

---

## 16. Technical Limitations
- Depends on transcript quality from upstream ASR.
- Current empirical validation is based on a descriptive case study ($N=1$); multi-domain benchmark expansion is ongoing.

---

## 17. Prior-Art & Legal Next Steps
- Conduct formal prior-art searches across USPTO, EPO, WIPO, and Google Patents.
- Review conceptual claim elements with institutional IP counsel.
