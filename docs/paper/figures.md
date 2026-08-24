# Paper Figure Specifications & Visual Architecture

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Target Figures**: Figures 1–8 for Publication and Presentation.

---

## Figure 1: Overall System Architecture

```mermaid
graph TD
    A[Multi-Party Meeting Audio/Media] --> B[PyAV C-Bindings In-Process Decoder]
    B --> C[16 kHz Mono Float32 Audio Stream]
    C --> D[Local OpenAI Whisper CPU Model]
    D --> E[Timestamped Transcript Turns]
    E --> F[Speaker Attribution & Normalization Layer]
    F --> G[11-Class Taxonomy Extractor]
    G --> H[Claim-Evidence-Temporal Verification Graph]
    H --> I[Evidence Sufficiency & Grounding Scorer]
    H --> J[Temporal Evolution Finite State Machine]
    H --> K[Contradiction & Conflict Resolution Engine]
    I --> L[Verified Meeting Facts]
    J --> L
    K --> L
    L --> M[Executive Brief Synthesizer]
    M --> N[Relational Persistence Layer: SQLite/PostgreSQL]
    N --> O[React Verification Dashboard]
```

---

## Figure 2: End-to-End Pipeline Execution Trace

```
File Upload (.wav/.mp3/.mp4)
  │ (SHA-256 Hash Stream & Size Check)
  ▼
In-Process PyAV Resampling
  │ (16,000 Hz, 1 Channel, float32)
  ▼
Local OpenAI Whisper
  │ (Timestamp Alignment & Segment Slicing)
  ▼
11-Class Information Extraction
  │ (Decisions, Action Items, Topics, Risks, Blockers)
  ▼
Claim–Evidence Verification Graph
  │ (Token Overlap Threshold >= 0.35, Citation Anchors)
  ▼
Temporal Evolution State Machine
  │ (Proposal -> Objection -> Modification -> Final Decision)
  ▼
Conflict Detection & Resolution Engine
  │ (Contradictory Deadlines/Owners -> OPEN / RESOLVED)
  ▼
Executive Brief & Action Matrix
  │ (Evidence Click-Through & Telemetry Log)
```

---

## Figure 3: Claim–Evidence Bipartite Graph

```
[ Extracted Claim Nodes ]                         [ Verbatim Transcript Segment Nodes ]
  ┌────────────────────────┐                        ┌──────────────────────────────┐
  │ Claim 1:               │ ─── Citation Edge ───► │ Segment 12 (10:15 - 10:30):  │
  │ "Deploy Auth Service"  │      (Sim = 0.88)      │ "Alice: We agreed to deploy  │
  └────────────────────────┘                        │  the auth service on Friday" │
                                                    └──────────────────────────────┘
  ┌────────────────────────┐                        ┌──────────────────────────────┐
  │ Claim 2:               │ ─── Citation Edge ───► │ Segment 18 (14:02 - 14:20):  │
  │ "Bob to update schema" │      (Sim = 0.92)      │ "Bob: I will update database │
  └────────────────────────┘                        │  schema by Tuesday morning"  │
                                                    └──────────────────────────────┘
```

---

## Figure 4: Temporal Decision Evolution FSM

```mermaid
stateDiagram-v2
    [*] --> PROPOSAL: "Let's deploy on Friday"
    PROPOSAL --> OBJECTION: "Weekend support is unavailable"
    OBJECTION --> MODIFICATION: "Let's move deployment to Monday morning"
    MODIFICATION --> CONSENSUS: "Agreed, team is present Monday"
    CONSENSUS --> FINAL_DECISION: Confirmed Monday Morning Release
    FINAL_DECISION --> [*]
```

---

## Figure 5: Conflict Detection & Resolution Workflow

```mermaid
flowchart TD
    A[Pairwise Claim Comparison] --> B{Same Entity / Task?}
    B -- No --> C[No Conflict]
    B -- Yes --> D{Contradictory Deadline or Owner?}
    D -- No --> C
    D -- Yes --> E{Later Consensus Statement Observed?}
    E -- Yes --> F[Status: RESOLVED<br/>Record Resolution Lineage]
    E -- No --> G[Status: OPEN<br/>Flag Disagreement in Brief]
```

---

## Figure 6: Architectural Ablation Progression (A0 $\to$ A4b)

```
A0: Raw Transcript ──────────────────────────────────────────► Direct LLM (F1: 0.571, Unsup: 20.0%)
A1: Cleaned Transcript ──────────────────────────────────────► Normalized LLM (F1: 0.667, Unsup: 14.0%)
A2: Speaker-Attributed Turns ────────────────────────────────► Speaker-Aware LLM (F1: 0.800, Unsup: 8.5%)
A3: Speaker Turns + Lexical Filter ──────────────────────────► Grounded Extractor (F1: 0.909, Unsup: 3.5%)
A4a: Static Graph (Claims + Citations) ──────────────────────► Verification Graph (F1: 0.909, Unsup: 1.8%)
A4b: Dynamic Graph (Claims + Citations + Temporal FSM) ──────► Full Proposed (F1: 1.000, Unsup: 0.0%)
```

---

## Figure 7: Controlled Evaluation Methodology

```
                   [ Curated Multi-Party Meeting Corpus ]
                                     │
                  ┌──────────────────┴──────────────────┐
                  ▼                                     ▼
        Development Split (20%)                  Test Split (80%)
        (Prompt Tuning & Heuristics)             (Cryptographically Frozen)
                                                        │
                                                        ▼
                                         Independent Blind Annotation
                                         (Cohen's κ Agreement Tracking)
                                                        │
                                                        ▼
                                         A0–A4b Automated Evaluation
                                         + Double-Blind Human Likert Study
```

---

## Figure 8: User vs. Research vs. Demo Data Isolation

```
                  ┌────────────────────────────────────────┐
                  │          APPLICATION GATEWAY           │
                  └───────────────────┬────────────────────┘
                                      │
        ┌─────────────────────────────┼─────────────────────────────┐
        ▼                             ▼                             ▼
  [ USER MODE ]              [ RESEARCH BENCHMARK ]          [ DEMO DATASET ]
  • User Uploads Only        • Curated Benchmark Only        • Sample Pre-baked Data
  • Real-Time Audio Engine   • Frozen Test Splits            • Offline Inspection
  • Zero Mock Placeholders   • Ground Truth Reference        • Demonstration Mode
  • Private DB Isolation     • Metric Computation            • Isolated Sandbox
```
