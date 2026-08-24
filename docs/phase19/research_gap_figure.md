# Research Landscape & Architecture Positioning Figure

**Document Version**: 1.0  
**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Target**: Visual representation of the research landscape and system positioning.

---

## Conceptual Hierarchy & Positioning Diagram

```
========================================================================================
LEVEL 1: AUTOMATIC SPEECH RECOGNITION (Foundation Layer)
  • OpenAI Whisper (Radford et al., 2023), PyAV C-bindings
  • Output: Raw verbatim text transcript with word timestamps
========================================================================================
                                       │
                                       ▼
========================================================================================
LEVEL 2: CONVERSATIONAL STRUCTURING & TAXONOMY (Traditional Extraction)
  • Classic Meeting Action & Decision Taggers (Purver et al., 2007; Fernau et al., 2012)
  • Output: Segmented speaker turns + isolated candidate entities
========================================================================================
                                       │
                                       ▼
========================================================================================
LEVEL 3: FACTUAL GROUNDING & CITATION BINDING (RAG & Fact-Checking)
  • Retrieval-Augmented Generation (Lewis et al., 2020), FactCC (Kryscinski et al., 2020)
  • Output: Candidate claims with token-overlap evidence links
========================================================================================
                                       │
                                       ▼
========================================================================================
LEVEL 4: DYNAMIC TEMPORAL REASONING & CONFLICT MODELING (Our Research Focus)
  • Multi-Turn Decision Evolution FSM (Proposal -> Objection -> Modification -> Decision)
  • Contradiction & Conflict Engine (Contradictory deadlines -> OPEN / RESOLVED states)
========================================================================================
                                       │
                                       ▼
========================================================================================
LEVEL 5: VERIFIED AUDITABLE EXECUTIVE BRIEF (Meeting Brief AI / A4b)
  • Synthesis strictly constrained to verified Claim-Evidence graph nodes
  • Output: Verifiable brief with interactive citation highlight & telemetry tracking
========================================================================================
```

---

## Literature Positioning Matrix

```mermaid
quadrantChart
    title Research Positioning: Evidence Grounding vs Temporal Reasoning
    x-axis Low Evidence Grounding --> High Evidence Grounding
    y-axis Static (No Temporal FSM) --> Dynamic (Temporal Evolution FSM)
    quadrant-1 Proposed System (Meeting Brief AI / A4b)
    quadrant-2 Temporal Tracking Systems
    quadrant-3 Direct Generative LLMs (A0)
    quadrant-4 Dense RAG & Fact-Checkers (Lewis et al., Thorne et al.)
    "Direct Prompting (A0)": [0.15, 0.15]
    "Classic Meeting NER (Purver et al.)": [0.25, 0.35]
    "Dense RAG (Lewis et al.)": [0.75, 0.20]
    "FactCC (Kryscinski et al.)": [0.80, 0.30]
    "Proposed A4b Pipeline": [0.95, 0.90]
```
