# Patent Search Log & Prior-Art Examination Record

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Search Scope**: USPTO Patent Public Search, Google Patents, EPO Espacenet (CPC Classifications: `G06F 40/20`, `G06F 40/30`, `G10L 15/26`, `H04M 3/56`).

---

## 1. Patent Database Search Log

| Search ID | Database | CPC / Keyword Query String | Date | Hits Reviewed | Relevant Hits | Notes |
|---|---|---|---|---|---|---|
| **PAT-S1** | USPTO / Google Patents | `("meeting summarization" OR "meeting intelligence") AND ("action item" OR "task extraction")` | 2026-08-22 | 38 | US 10,818,292 (Microsoft) | Discloses keyword & NLP action item tracking from call audio. |
| **PAT-S2** | USPTO / Espacenet | `("meeting summary" AND "diarization" AND "speaker") AND ("decision")` | 2026-08-22 | 24 | US 11,244,124 (Cisco) | Discloses speaker-attributed topic and decision tagging in meetings. |
| **PAT-S3** | USPTO | `("conversational summary" AND "citation" OR "grounding")` | 2026-08-22 | 19 | US 11,580,314 (Google) | Discloses transcript turn highlighting for summary sentences. |
| **PAT-S4** | USPTO / Espacenet | `("meeting" AND "speech recognition") AND ("action item extraction")` | 2026-08-22 | 42 | US App 2023/0289547 (Zoom) | Discloses end-to-end ML model for action item generation from audio. |
| **PAT-S5** | USPTO | `("speech-to-text" AND "meeting" AND "real-time intelligence")` | 2026-08-22 | 31 | US 11,107,466 (Otter.ai) | Discloses live transcription with automated keyword summary highlights. |
| **PAT-S6** | USPTO | `("meeting" AND "decision evolution" OR "temporal state machine")` | 2026-08-22 | 8 | 0 Direct | No direct prior patent found combining FSM decision lifecycles with bipartite meeting graphs. |
| **PAT-S7** | USPTO | `("meeting brief" AND "conflict detection" AND "evidence graph")` | 2026-08-22 | 6 | 0 Direct | No direct prior patent found combining explicit OPEN/RESOLVED conflict states with sufficiency scoring. |

---

## 2. Examination Finding
- Prior art covers individual pieces: speech-to-text meeting summaries (PAT-01 to PAT-05), basic action item extraction (PAT-01, PAT-02), and transcript text highlighting (PAT-04).
- The intermediate **Claim–Evidence–Temporal Verification Graph** combining multi-factor sufficiency scoring ($S_{\text{tok}} + S_{\text{spk}} + S_{\text{com}}$), multi-turn decision evolution FSM (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`), and conflict state tracking (`OPEN`/`RESOLVED`) represents a potentially differentiating architectural combination requiring professional patent attorney review.
