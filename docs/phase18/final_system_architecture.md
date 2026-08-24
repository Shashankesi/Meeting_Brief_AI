# Final System Architecture & Component Trace

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**System Title**: Evidence-Grounded Meeting Brief AI

---

## 1. Complete End-to-End Pipeline

```
                              [ REAL MEETING AUDIO / VIDEO / TRANSCRIPT ]
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 1. INGESTION & SAFETY │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │  2. PyAV DECODING     │
                                      │   (16 kHz float32)    │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 3. WHISPER LOCAL STT  │
                                      │  (Thread-Safe CPU)    │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 4. SPEAKER ATTRIBUTION│
                                      │   & NORMALIZATION     │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │  5. 11-CLASS SEMANTIC │
                                      │      EXTRACTION       │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 6. CLAIM–EVIDENCE     │
                                      │     GRAPH LAYER       │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 7. EVIDENCE           │
                                      │    SUFFICIENCY CHECK  │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 8. TEMPORAL EVOLUTION │
                                      │        ENGINE         │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │  9. CONFLICT ENGINE   │
                                      │   (OPEN / RESOLVED)   │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 10. HALLUCINATION     │
                                      │     VERIFICATION      │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 11. BRIEF SYNTHESIS   │
                                      │   & DB PERSISTENCE    │
                                      └───────────┬───────────┘
                                                  │
                                                  ▼
                                      ┌───────────────────────┐
                                      │ 12. USER DASHBOARD    │
                                      │   & CITATION VIEWER   │
                                      └───────────────────────┘
```

---

## 2. Component Taxonomy: Existing Foundation Models vs. Our Processing Layers

| Pipeline Layer | Component Name | Classification | Origin / Implementation Details |
|---|---|---|---|
| **Media Demuxing** | PyAV Audio Resampler | Foundation / 3rd-Party Library | FFmpeg C-bindings compiled in-process to output 16kHz mono `float32`. |
| **Speech-to-Text** | OpenAI Whisper (`tiny`/`base`) | Foundation Model | Open-source foundation ASR model executed locally on CPU. Disclaimed as prior art. |
| **Model Runtime** | PyTorch / Python C-API | Runtime Framework | Open-source execution framework for CPU tensor operations. |
| **Ingestion Gate** | SHA-256 Duplicate Check & Sanitizer | **Our Engineering Layer** | Prevents redundant processing, enforces 250MB gate, neutralizes path traversal. |
| **Turn Processing** | Speaker Attribution & Segmenter | **Our Processing Layer** | Formats timestamp intervals, assigns speaker identities, normalizes conversational text. |
| **Taxonomy Engine** | 11-Class Information Extractor | **Our Processing Layer** | Extracts decisions, action items, topics, risks, questions with strict fallback guards. |
| **Citation Graph** | Claim–Evidence Verification Graph | **Our Core Architecture** | Bidirectional graph linking structured claims to verbatim transcript turn nodes. |
| **Confidence Scoring**| Multidimensional Sufficiency Scorer | **Our Core Architecture** | Computes composite score across token overlap, temporal proximity, and speaker consistency. |
| **Temporal FSM** | Decision & Action Evolution Engine | **Our Core Architecture** | State machine tracing `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`. |
| **Contradiction Engine**| Conflict Detection & Resolution Layer | **Our Core Architecture** | Identifies overlapping incompatible deadlines/owners and tracks `OPEN`/`RESOLVED` state. |
| **Hallucination Gate** | Unsupported Claim Verifier | **Our Core Architecture** | Rejects ungrounded LLM inferences; forces `"Evidence unavailable"` when unbacked. |
| **Synthesis Layer** | Executive Brief Synthesizer | **Our Processing Layer** | Generates verified summary cards and hybrid action table with telemetry instrumentation. |
| **User Interface** | React + Vite Verified Dashboard | **Our Engineering Layer** | Interactive UI with evidence click-to-highlight, mode isolation, and temporal charts. |

---

## 3. Data Flow & Representation Contracts

1. **Audio Array Contract**: `np.ndarray` of type `np.float32`, shape `(N,)`, sampled at 16,000 Hz, amplitude normalized in `[-1.0, 1.0]`.
2. **Segment Contract**: Dict containing `segment_index`, `speaker_id`, `speaker_name`, `timestamp_start` (`HH:MM:SS`), `timestamp_end`, `seconds_start`, `seconds_end`, `clean_text`.
3. **Claim Node Contract**: Dict containing `claim_id`, `claim_type`, `claim_text`, `speaker_name`, `confidence_score` (`[0.0, 1.0]`), `verification_status` (`SUPPORTED` / `UNSUPPORTED`).
4. **Evidence Edge Contract**: Dict containing `claim_id`, `segment_id`, `relationship_type` (`SUPPORTS`, `SUPERSEDES`, `CONTRADICTS`), `similarity_score`, `quote_text`.
5. **Conflict Contract**: Dict containing `conflict_id`, `conflict_type`, `description`, `claim_ids`, `status` (`OPEN` / `RESOLVED`), `resolution_notes`.
