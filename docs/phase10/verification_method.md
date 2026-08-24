# Verification Method & Evidence Sufficiency Formulation

## 1. Evidence Sufficiency Score (0–100)
The Evidence Sufficiency Score $S_{\text{evidence}}$ is a transparent linear combination of six contributing verifiable factors:

$$S_{\text{evidence}} = S_{\text{sem}} + S_{\text{lex}} + S_{\text{spk}} + S_{\text{temp}} + S_{\text{ent}} + S_{\text{com}}$$

| Factor | Weight Range | Evaluation Criteria |
| :--- | :--- | :--- |
| **Semantic Similarity ($S_{\text{sem}}$)** | 0 – 25 | Scaled contextual embedding & token similarity between claim and candidate transcript utterance. |
| **Lexical Support ($S_{\text{lex}}$)** | 0 – 20 | Direct token and n-gram overlap between claim and grounding segment. |
| **Speaker Consistency ($S_{\text{spk}}$)** | 0 – 20 | Attribution verification between claimed speaker and turn speaker (0 on mismatch penalty). |
| **Temporal Consistency ($S_{\text{temp}}$)** | 0 – 15 | Alignment of stated deadlines and turn timestamp windows. |
| **Entity Consistency ($S_{\text{ent}}$)** | 0 – 10 | Exact entity preservation (e.g. PostgreSQL, Redis, blue-green, Swagger). |
| **Commitment Strength ($S_{\text{com}}$)** | 0 – 10 | Affirmative intent markers (`agreed to`, `we decided`, `will handle`). |

---

## 2. Multi-Stage Verification Pipeline
Every generated claim passes through:
1. **Candidate Retrieval**: Token-indexed segment filtering.
2. **Semantic Check**: Verifies overlap threshold ($\tau = 0.35$).
3. **Speaker Check**: Verifies diarization attribution.
4. **Timestamp Temporal Check**: Verifies chronological ordering.
5. **Entity Check**: Validates preservation of technical nouns and parameters.
6. **Conflict Inspection**: Flags association with active unresolved conflicts.
7. **Verification Status**: Assigns `SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTED`, or `UNRESOLVED`.
