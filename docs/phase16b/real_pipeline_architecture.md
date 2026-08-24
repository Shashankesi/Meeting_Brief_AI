# Real Audio Pipeline Architecture & Hardened Processing Contract

## 1. System Pipeline Overview

```
                 [ Client Upload (Audio / Video / Transcript) ]
                                      │
                                      ▼
                        [ 1. Ingestion & Security ]
                        - SHA-256 Hash Duplicate Check
                        - Max Upload Size Gate (250 MB)
                        - Extension & Header Verification
                                      │
                                      ▼
                        [ 2. PyAV Media Decoding ]
                        - Container Parse (MP3 / WAV / M4A / MP4 / MKV)
                        - Direct Stream Resample: 16,000 Hz, Mono, float32
                        - Audio Energy / Non-Silence Verification
                                      │
                                      ▼
                        [ 3. Local Whisper Speech-to-Text ]
                        - Thread-Safe Model Cache (Default: tiny, CPU)
                        - Timestamp-Aligned Segment Extraction
                                      │
                                      ▼
                   [ 4. Speaker Attribution & Segmentation ]
                        - Dialogue Turn Parser & Preprocessing
                        - Non-fabricating Heuristic Attribution
                                      │
                                      ▼
                   [ 5. 11-Class Multi-Stage Extraction ]
                        - Decisions, Action Items, Topics, Risks, Questions
                        - "Not Specified" Fallbacks for Owners & Deadlines
                        - Meta-Summary Filter & Recommendation Disambiguation
                                      │
                                      ▼
                        [ 6. Evidence Grounding ]
                        - Lexical & Semantic Token Alignment (Threshold: 0.35)
                        - Bidirectional Segment Citation Binding
                                      │
                                      ▼
                   [ 7. Temporal & Conflict Verification ]
                        - Decision & Action Evolution FSM Tracking
                        - Semantic Conflict Detection (OPEN / RESOLVED)
                                      │
                                      ▼
                    [ 8. Executive Brief & Persistence ]
                        - Structured Markdown Synthesis
                        - Real Timing Breakdown Telemetry
                        - SQLite/PostgreSQL Database Commit
```

---

## 2. Audio Processing Contracts

| Parameter | Value / Contract |
|---|---|
| **Supported Container Formats** | WAV, MP3, M4A, MP4, MKV, FLAC, OGG, WEBM |
| **Decoding Engine** | PyAV (direct FFmpeg C-bindings, no external CLI dependency) |
| **Resampled Sample Rate** | 16,000 Hz |
| **Channels** | 1 (Mono) |
| **Data Type** | `numpy.float32`, normalized to `[-1.0, 1.0]` |
| **Silence / Unintelligible Rejection** | Mean square energy $< 10^{-7}$ raises descriptive `AudioProcessingError` |
| **Whisper Model Default** | `tiny` (39M parameters, CPU execution, local processing) |
| **Model Thread Safety** | `threading.Lock()` cached singleton per process |

---

## 3. Extraction & Hallucination Guard Contracts

1. **Explicit Attribution**:
   - Action item owners not explicitly stated default to `"Not specified"`.
   - Action item deadlines not explicitly stated default to `"Not specified"`.
2. **Recommendation vs Decision**:
   - Tentative or hypothetical suggestions (*"We might consider..."*, *"Should we..."*) are classified as Suggestions or Questions, never confirmed Decisions.
3. **Summary Statement Filter**:
   - Trailing summaries (*"To summarize: ..."*) are filtered from being falsely extracted as new decisions or actions.
4. **Citation Binding**:
   - Every extracted claim is anchored to exact source segment IDs `[segment_indices]`. Uncited claims are marked `"Evidence unavailable"`.

---

## 4. Performance & Telemetry Tracking

Every meeting execution logs and persists actual elapsed processing times:
```json
{
  "transcription_time_sec": 1.842,
  "extraction_time_sec": 0.312,
  "evidence_grounding_time_sec": 0.085,
  "temporal_reasoning_time_sec": 0.045,
  "brief_generation_time_sec": 0.092,
  "total_pipeline_time_sec": 2.376
}
```
