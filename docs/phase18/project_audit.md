# Complete Project Audit & Technical Inventory

**Project**: Evidence-Grounded Meeting Brief AI  
**Repository Path**: `C:\Users\Shashank\OneDrive\Desktop\Meeting_Brief_AI`  
**Audit Scope**: System Architecture, Codebase Modules, Database Schemas, API Surface, Frontend Architecture, Research Framework, Patent Package, and Verification Status.

---

## 1. Current Architecture & Pipeline Trace

```
[ Client / Browser ]
        │ HTTP (FormData / JSON)
        ▼
[ FastAPI Backend Gateway (Port 8000) ]
        │
        ├─► 1. Ingestion & Security Guard (SHA-256 Hash Duplicate Check, Max Size 250MB, Path Traversal Sanitization)
        │
        ├─► 2. In-Process PyAV Demuxing & Normalization (16,000 Hz, Mono, float32 [-1.0, 1.0])
        │
        ├─► 3. Local Whisper Speech Recognition (Thread-Safe Cached Singleton, CPU Execution, Timestamp Alignment)
        │
        ├─► 4. Speaker Attribution & Segmentation (Turn Chunking, Speaker ID Mapping)
        │
        ├─► 5. 11-Class Information Extraction (Decisions, Action Items, Topics, Risks, Questions, Blockers, etc.)
        │
        ├─► 6. Evidence Grounding & Sufficiency Scoring (Token Set Overlap, Cosine Similarity, Citation Binding)
        │
        ├─► 7. Temporal Reasoning & Evolution Engine (FSM Tracking: Proposal -> Modification -> Final Decision)
        │
        ├─► 8. Conflict Detection & Resolution Engine (Semantic & Temporal Contradiction Detection, OPEN/RESOLVED States)
        │
        ├─► 9. Hallucination Verification (Claim-level Verification against Verbatim Transcripts)
        │
        ├─► 10. Brief Synthesis & Telemetry (Structured Markdown Cards, Hybrid Action Table, Real Stage Runtimes)
        │
        └─► 11. Relational Persistence (SQLAlchemy ORM -> SQLite / PostgreSQL)
```

---

## 2. Major Backend Services & Modules (`backend/app/services/`)

| Service Module | Responsibility | Core Functions / Classes |
|---|---|---|
| `transcription.py` | Audio ingestion, PyAV 16kHz decoding, thread-safe Whisper caching | `load_audio_to_numpy_array`, `get_whisper_model`, `validate_media_file`, `transcribe_audio_file` |
| `preprocessing.py` | Transcript normalization, filler word removal, timestamp parsing | `preprocess_segments`, `clean_transcript_text` |
| `extractor.py` | 11-class taxonomy extraction, negative heuristic filtering | `extract_structured_information`, `classify_transcript_segment` |
| `evidence_grounding.py` | Citation binding, token overlap & cosine similarity | `ground_claims_with_evidence`, `compute_token_overlap_score` |
| `confidence_scorer.py` | Multidimensional evidence sufficiency scoring | `compute_evidence_confidence_score` |
| `temporal_engine.py` | Graph construction, claim relationships, temporal ordering | `build_claims_and_evidence_graph` |
| `evolution_engine.py` | Finite state machine tracking for decisions and action items | `track_decision_evolution`, `track_action_evolution` |
| `conflict_engine.py` | Semantic contradiction and conflicting deadline/owner detection | `detect_and_resolve_conflicts` |
| `claim_verifier.py` | Holistic claim-level verification and summary generation | `verify_all_claims` |
| `hallucination_checker.py` | Unsupported assertion identification and hallucination metrics | `verify_extracted_claims` |
| `brief_generator.py` | Executive brief and agenda synthesis | `generate_evidence_grounded_brief` |
| `baseline_runner.py` | Unconstrained baseline brief generation for A0 evaluation | `run_baseline_summary` |
| `llm_providers.py` | Offline deterministic heuristic engine and optional cloud LLM providers | `BaseLLMProvider`, `OfflineHeuristicProvider`, `get_llm_provider` |

---

## 3. Database Entities & Relational Schema (`backend/app/models.py`)

- `Meeting`: Primary meeting container (metadata, duration, file hash, status, quantitative metrics, telemetry breakdown, mode tag).
- `Participant`: Speaker profiles, speaking duration, utterance counts.
- `TranscriptSegment`: Granular timestamped dialogue turns with clean/raw text and topic tags.
- `Topic`: Agenda and topic clusters with segment references.
- `Decision`: Grounded decisions with evidence quotes and confidence scores.
- `ActionItem`: Action commitments with explicit Task, Owner, Deadline, Priority, and Status.
- `Question`: Inquired questions and resolved answers.
- `Risk`: Operational/technical risks with impact ratings.
- `UnresolvedIssue`: Open architectural/operational debates.
- `FollowUpItem`: Recommended follow-up tasks.
- `MeetingClaim`: Atomic verified claims anchored to graph nodes.
- `EvidenceReference`: Weighted graph edges linking claims to transcript segments.
- `ClaimRelationship`: Inter-claim relationships (`SUPERSEDES`, `CONTRADICTS`, `SUPPORTS`).
- `ClaimConflict`: Contradictory decision/deadline/owner instances with status (`OPEN`, `RESOLVED`).
- `DecisionEvolution`: Multi-turn decision lifecycle lineages.
- `ActionEvolution`: Action item modification lineages.
- `GroundTruthAnnotation`: Reference annotations for benchmark evaluation.
- `HumanEvaluation`: Double-blind human study Likert evaluation records.
- `ExperimentRun`: A0–A4b ablation execution logs and metrics.
- `PromptVersion`: Version-controlled extraction and summarization prompts.

---

## 4. API Endpoints Surface (`backend/app/routers/`)

- `/api/v1/meetings`: CRUD, mode-based listing (`user`, `research`, `demo`), upload, speaker renaming, segment retrieval.
- `/api/v1/temporal`: Graph queries, decision lineages, action lineages, conflict listings.
- `/api/v1/dataset`: Benchmark statistics, test set freeze (`/freeze-test`), privacy anonymization, dataset export.
- `/api/v1/annotations`: Ground truth annotation submission, multi-annotator disagreement resolution.
- `/api/v1/evaluation`: Quantitative metrics computation, human evaluation Likert submission.
- `/api/v1/experiments`: A0–A4b ablation runner, statistical comparison analysis.
- `/api/v1/reports`: LaTeX summary generation, CSV export, HTML research brief export.
- `/api/v1/chat`: Conversational Q&A grounded strictly in meeting evidence.
- `/health` & `/api/v1/health`: Operational health check monitoring.

---

## 5. Frontend Architecture (`frontend/src/`)

- **Design System**: Vanilla Tailwind CSS + Glassmorphism aesthetic tokens.
- **Views**:
  - `User Mode`: Clean production dashboard for real user uploads. Starts empty when no user uploads exist.
  - `Research Benchmark`: Dataset partitioning, ground truth validation, ablation matrix, statistical analysis.
  - `Demo Mode`: Self-contained demonstration meetings.
- **Core Components**:
  - `MeetingBriefView`: Executive summary, hybrid action table, decisions, risks, unresolved issues.
  - `TranscriptExplorer`: Timestamp-aligned transcript viewer with evidence click-to-highlight.
  - `TemporalEvolutionGraph`: Visual timeline of proposal -> modification -> final decision.
  - `ConflictResolverModal`: Interactive conflict resolution view.
  - `UploadModal`: 3-step audio/document ingestion wizard with duplicate collision handling.

---

## 6. Test Suite & Quality Status

- **Total Backend Tests**: 111 tests passing (0 failures).
- **Test Categories**: Audio container decoding, PyAV resampling, Whisper caching, duplicate upload detection, error UX diagnostics, 11-class extraction, temporal FSM, conflict resolution, security path sanitization, data isolation, and API contracts.
- **Frontend Build**: Vite production compilation succeeds in <2.0s with 0 TypeScript/build errors.

---

## 7. Known System Limitations

1. **Local CPU Latency**: Whisper CPU transcription requires ~0.8s–1.8s per minute of speech on modern CPUs; batching recommended for multi-hour audio streams.
2. **Speaker Attribution**: Uses acoustic segment alignment and heuristic turn attribution; does not claim dedicated neural multi-speaker embedding diarization (e.g. PyAnnote).
3. **Dataset Scale**: Controlled research benchmark consists of curated multi-turn conversational meetings; statistical generalizability requires expanded cross-domain corpora.
