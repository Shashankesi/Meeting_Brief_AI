# Research & Technical Contribution Statement

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Subject**: Delineation of Existing Technologies, Engineering Integration, Proposed Architecture, and Research Contributions.

---

## 1. Existing Technologies Used (Disclaimed as Prior Art)

The Meeting Brief AI system leverages several standard open-source and foundational building blocks:
- **Automatic Speech Recognition (ASR)**: OpenAI Whisper (`tiny`, `base`) for acoustic transcription and initial word-level timestamp generation.
- **Media Decoding**: PyAV (in-process FFmpeg C-bindings) for multi-container audio/video demuxing and 16 kHz mono resampling.
- **Deep Learning Runtime**: PyTorch and NumPy for tensor processing and floating-point array operations.
- **Backend & Database Infrastructure**: FastAPI, Starlette, Pydantic, and SQLAlchemy ORM with SQLite / PostgreSQL.
- **Frontend Stack**: React 18, TypeScript, Vite, Tailwind CSS, and Lucide React.
- **Optional Language Model Providers**: Offline deterministic heuristic rule engine (default), with optional integration for Google Gemini, OpenAI GPT, Anthropic Claude, and Ollama.

---

## 2. Engineering Integration

Our engineering integration addresses operational friction in multi-modal meeting processing:
- **In-Process Audio Processing**: Eliminated external `ffmpeg.exe` CLI dependencies by compiling direct PyAV C-binding decoders that output 16kHz mono `float32` arrays directly into CPU memory.
- **Thread-Safe Model Caching**: Implemented thread-safe singleton cache with `threading.Lock()` to prevent redundant model instantiation under concurrent requests.
- **Zero-Ghost State Recovery**: Implemented transactional state updates ensuring interrupted jobs transition to `status="failed"` with descriptive diagnostics.
- **Duplicate Ingestion Guard**: SHA-256 stream hashing on upload preventing accidental duplicate meetings with user override options.

---

## 3. Proposed Processing Architecture

Our primary architectural development is the **Claim–Evidence–Temporal Verification Layer** positioned between raw transcript segments and executive brief synthesis:

1. **11-Class Information Taxonomy**: Decomposing unstructured conversational dialogue into formal categories (Decisions, Action Items, Topics, Questions, Answers, Risks, Blockers, Unresolved Issues, Recommendations, General Statements, Summary Statements) with strict negative-filter heuristics.
2. **Claim–Evidence Graph Layer**: Constructing a bidirectional bipartite graph where extracted assertion nodes are anchored to specific transcript turn nodes via weighted evidence edges.
3. **Multidimensional Evidence Sufficiency Scoring**: Quantifying support confidence using a composite formula evaluating token set overlap, speaker consistency, temporal proximity, and commitment strength.
4. **Temporal Evolution State Machine**: Modeling the chronological evolution of decisions (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`) and action items (`ASSIGNMENT` $\to$ `REVISED_DEADLINE` $\to$ `FINAL_COMMITMENT`).
5. **Semantic Conflict Detection & Resolution**: Identifying competing stakeholder commitments, contradictory deadlines, and unresolved debates, maintaining explicit `OPEN` vs `RESOLVED` states.

---

## 4. Research Contribution

The scientific contribution evaluated in our empirical study encompasses:
- **Controlled Component Attribution**: Demonstrating through ablation configurations (A0 $\to$ A1 $\to$ A2 $\to$ A3 $\to$ A4a $\to$ A4b) the quantitative impact of speaker awareness, lexical evidence grounding, and temporal state machines on Decision F1, Action F1, and hallucination reduction.
- **Evidence-Grounded Verification Paradigm**: Demonstrating that grounding extracted claims to verbatim utterances reduces unsupported assertions from 20.0% (A0) to 0.0% (A4b) on the benchmark test suite.
- **Benchmarking & Annotation Infrastructure**: Formulating a reproducible annotation protocol with independent annotator blinding, Cohen's $\kappa$ inter-annotator agreement tracking, and cryptographic test set freeze mechanics.

---

## 5. Explicit Limitations & Non-Claims

- **No Claim of General Superiority**: Current statistical results reflect controlled benchmark case studies ($N=5$ multi-turn meetings). Broader generalization across hundreds of real-world domains remains an area for future research.
- **No Claim of Neural Diarization**: Speaker attribution relies on acoustic segment alignment and text-heuristic formatting rather than proprietary neural voice embedding clustering.
- **Legal Patentability**: Technical novelty and claim concepts articulated in this repository represent engineering disclosures intended for professional patent attorney review and prior-art search evaluation, not certified legal grants.
