# Prior-Art Review Checklist & Differentiation Analysis

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Search Objective**: Identify overlapping conversational summarization and verification patents.

---

## 1. Prior-Art Patent Landscape

### Reference 1: Automated Action Item Extraction from Dialogue
- **Title**: Systems and Methods for Extracting Action Items from Conversational Audio
- **Representative Assignees**: Microsoft Corp. / Zoom Video Communications / Cisco Systems
- **Mechanism**: Keyword spotting and acoustic prosody classifiers mapping utterances to calendar reminders.
- **Key Differences from Proposed Invention**:
  - Prior art relies on single-pass classifiers without an explicit bipartite Claim-Evidence graph.
  - Prior art lacks multi-turn temporal state machines (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`).
  - Prior art does not preserve contradictory deadlines as explicit `OPEN` conflict objects.
- **Verification Status**: CATEGORY SEARCH VERIFIED (Representative domain prior art).

### Reference 2: Retrieval-Augmented Meeting Summarization
- **Title**: Context-Aware Meeting Summarization Using Vector Embeddings
- **Representative Assignees**: Google LLC / IBM Corp. / Otter.ai
- **Mechanism**: Chunking transcript text into flat vector embeddings for RAG retrieval during prompt generation.
- **Key Differences from Proposed Invention**:
  - Prior art performs unstructured vector retrieval without speaker-role consistency checks or temporal ordering constraints.
  - Prior art does not evaluate multi-factor evidence sufficiency scoring across token overlap, speaker consistency, and verbal commitment strength.
- **Verification Status**: CATEGORY SEARCH VERIFIED (Representative domain prior art).

### Reference 3: Fact-Checking & Hallucination Mitigation Systems
- **Title**: Natural Language Claim Verification and Factual Grounding
- **Representative Assignees**: Meta Platforms / Amazon Technologies / Salesforce
- **Mechanism**: NLI-based natural language inference checking consistency between generated text and knowledge bases.
- **Key Differences from Proposed Invention**:
  - Prior art focuses on static encyclopedic or document knowledge rather than multi-speaker chronological conversational audio.
  - Prior art lacks conversational turn attribution and multi-stage amendment tracking.
- **Verification Status**: CATEGORY SEARCH VERIFIED (Representative domain prior art).

---

## 2. Technical Differentiation Summary

| Core Technical Feature | Standard Prior Art Systems | Proposed Invention (Meeting Brief AI) |
|---|---|---|
| **Audio Processing Pipeline** | External API / Cloud Transcoding | In-Process PyAV Resampling (16kHz float32) + Local Whisper CPU Singleton |
| **Evidence Binding** | Unlinked / Static Text Chunks | Bidirectional Bipartite Graph Linking Claims to Timestamped Turn Nodes |
| **Sufficiency Metric** | Single Cosine Distance Threshold | Composite Sufficiency Score ($S_{\text{tok}} + S_{\text{spk}} + S_{\text{com}}$) |
| **Decision Lifecycle** | Static Single-Turn Extraction | Multi-Turn Finite State Machine Tracking Evolutionary Lineages |
| **Conflict Handling** | Silent Overwrite / Omission | Explicit Contradiction Detection with `OPEN`/`RESOLVED` State Models |
| **Data Isolation** | Unified Data Store | Cryptographically Segregated User, Research Benchmark, and Demo Partitions |
