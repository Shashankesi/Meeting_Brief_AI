# Patent Differentiation & Prior-Art Legal Analysis

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Disclaimer**: This document provides technical comparative analyses for patent counsel. It does not constitute a legal opinion or formal patentability determination.

---

## 1. Analysis vs. US Patent 10,818,292 (Microsoft Corp.)
- **1. Disclosed Subject Matter**: Systems and methods for detecting action items and task commitments from conversational dialogue using acoustic features and text classifiers.
- **2. Our Implementation**: In-process PyAV decoding, local Whisper STT, 11-class extraction, bipartite Claim-Evidence graph, sufficiency scoring, FSM temporal evolution, and conflict detection.
- **3. Technical Overlaps**: Automated identification of action items from spoken dialogue.
- **4. Technical Differences**: US 10,818,292 performs single-pass task extraction. Our system constructs a bipartite graph linking claims to transcript turn nodes, evaluates composite sufficiency scores, and models chronological revisions (`ASSIGNMENT` $\to$ `REVISION` $\to$ `FINAL_COMMITMENT`).
- **5. Technical Nature of Difference**: YES (Graph data structures and algorithmic state machines).
- **6. Supported in Codebase**: YES (`evolution_engine.py`, `temporal_engine.py`, `evidence_grounding.py`).
- **7. Experimentally Evaluated**: YES (Ablation A2 vs A4b).
- **8. Potential Impact on Novelty**: Low to moderate on basic extraction; does not disclose graph-FSM verification combination.
- **9. Potential Impact on Inventive Step**: Requires patent counsel assessment.
- **10. Status**: **Requires patent counsel assessment.**

---

## 2. Analysis vs. US Patent Application 2023/0289547 (Zoom Video Communications)
- **1. Disclosed Subject Matter**: End-to-end meeting summary generation and action item extraction using machine learning models deployed in cloud meeting infrastructure.
- **2. Our Implementation**: Local CPU execution, thread-safe Whisper caching, 11-class taxonomy, bipartite verification graph, temporal decision FSM, and conflict detection.
- **3. Technical Overlaps**: Generating executive summaries and action items from multi-party meetings.
- **4. Technical Differences**: US 2023/0289547 relies on direct generative language models. Our system incorporates an intermediate verification graph that filters ungrounded assertions before brief synthesis, models multi-turn decision evolution, and preserves explicit `OPEN` conflict states.
- **5. Technical Nature of Difference**: YES (Intermediate verification layer and state machine tracking).
- **6. Supported in Codebase**: YES (`claim_verifier.py`, `hallucination_checker.py`, `conflict_engine.py`).
- **7. Experimentally Evaluated**: YES (A0 baseline vs A4b proposed).
- **8. Potential Impact on Novelty**: Low on generic summarization; does not disclose verification graph mechanisms.
- **9. Potential Impact on Inventive Step**: Requires patent counsel assessment.
- **10. Status**: **Requires patent counsel assessment.**

---

## 3. Analysis vs. US Patent 11,580,314 (Google LLC)
- **1. Disclosed Subject Matter**: Generating conversational summaries with turn attribution and highlighted citation snippets.
- **2. Our Implementation**: Multi-factor sufficiency scoring ($S_{\text{comp}}$), bipartite claim-evidence graph, multi-turn decision evolution FSM, and conflict detection.
- **3. Technical Overlaps**: Associating summary sentences with cited transcript turns.
- **4. Technical Differences**: US 11,580,314 links flat summary sentences to text snippets. Our system structures claims into an 11-class formal taxonomy, scores evidence across token overlap, speaker alignment, and verbal commitment strength, and enforces FSM decision lifecycle transitions.
- **5. Technical Nature of Difference**: YES (Multidimensional scoring and temporal FSM lifecycle).
- **6. Supported in Codebase**: YES (`confidence_scorer.py`, `evolution_engine.py`).
- **7. Experimentally Evaluated**: YES (A3 vs A4a vs A4b).
- **8. Potential Impact on Novelty**: Moderate on citation linking; does not disclose composite sufficiency formula or decision evolution FSM.
- **9. Potential Impact on Inventive Step**: Requires patent counsel assessment.
- **10. Status**: **Requires patent counsel assessment.**

---

## 4. Overall Patent Counsel Recommendation
The specific computer-implemented combination of:
1. In-process audio demuxing and 16 kHz mono float32 normalization;
2. 11-class taxonomy extraction with negative heuristic filtering;
3. Bipartite Claim–Evidence graph construction with composite sufficiency scoring;
4. Multi-turn decision evolution state machines (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`);
5. Explicit contradiction modeling with `OPEN` / `RESOLVED` status objects;

represents a coherent technical architecture for conversational verification. We recommend preparing formal patent claims focused on this verification combination for professional review under 35 U.S.C. § 101, § 102, and § 103.
