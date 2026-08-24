# Known vs. Potentially Distinctive Aspects

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Purpose**: Rigorous segregation of disclaimed standard components from potentially differentiating architectural combinations.

---

## Section A: Standard & Well-Known Components (Disclaimed as Prior Art)

The following technologies and mechanisms represent established, publicly available components and are explicitly disclaimed as baseline building blocks:
1. **Automatic Speech Recognition (ASR)**: Foundation models such as OpenAI Whisper (Radford et al., 2023) for acoustic speech-to-text decoding.
2. **Media Demuxing and Decoding**: FFmpeg C-libraries and PyAV bindings for reading standard audio/video containers and resampling audio to 16 kHz.
3. **Generative Language Modeling**: Transformer-based LLMs (e.g. GPT, Claude, Gemini, LLaMA) for generating abstractive text summaries from natural language prompts.
4. **Basic Dialogue Segmentation**: Splitting transcripts into chronological turns based on timestamp markers or speaker change points.
5. **Basic Information Extraction (NER)**: Using regular expressions or sequence taggers to identify candidate action items or dates.
6. **Dense Vector Retrieval (Standard RAG)**: Chunking documents into embeddings and retrieving top-$k$ passages via cosine similarity (Lewis et al., 2020).
7. **Relational Database Storage**: Persisting extracted entities in relational database tables (SQLite / PostgreSQL) via ORM frameworks.

---

## Section B: Combined Processing Architecture

While individual components are known, standard systems deploy them as disjointed pipelines:
$$\text{Audio} \longrightarrow \text{ASR} \longrightarrow \text{Direct LLM Prompt} \longrightarrow \text{Summary Text}$$

Our proposed pipeline introduces an intermediate **Claim–Evidence–Temporal Verification Layer**:
$$\text{Audio} \longrightarrow \text{ASR} \longrightarrow \text{11-Class Taxonomy} \longrightarrow \text{Bipartite Graph} \longrightarrow \text{Temporal FSM} \longrightarrow \text{Conflict Engine} \longrightarrow \text{Verified Brief}$$

This architectural combination enforces strict bidirectional verification before any executive brief text is emitted.

---

## Section C: Potentially Distinctive Aspects

*Note: The items below represent potentially differentiating aspects requiring further prior-art and legal analysis by registered patent counsel.*

1. **Bipartite Conversational Claim–Evidence Graph**:
   - Explicitly structuring extracted meeting claims as graph nodes bidirectionally bound to verbatim transcript turn segments and timestamp spans.
2. **Multi-Factor Evidence Sufficiency Scoring ($S_{\text{comp}}$)**:
   - Calculating verification confidence using a composite formula evaluating token set overlap ($S_{\text{tok}}$), speaker role consistency ($S_{\text{spk}}$), and verbal commitment strength ($S_{\text{com}}$).
3. **Finite State Machine for Multi-Turn Decision Evolution**:
   - Tracking the chronological evolution of conversational proposals across four formal states: `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`, ensuring obsolete early proposals are superseded.
4. **Explicit Conflict & Contradiction State Modeling**:
   - Detecting competing task assignments and contradictory deadlines between participants, maintaining explicit `OPEN` versus `RESOLVED` states in the final executive brief.
5. **Auditable Verification-Gated Brief Synthesis**:
   - Conditioning brief generation on verified graph nodes, replacing ungrounded generative assertions with transparent `"Evidence unavailable"` disclosures.
