# Claim–Evidence Relational Graph Model

## 1. Relational Entities

### `MeetingClaim` (`meeting_claims`)
- `id` (Integer PK)
- `claim_id` (String Index e.g. "claim_001")
- `meeting_id` (ForeignKey to `meetings.id`)
- `claim_type` (String: 11-class taxonomy)
- `claim_text` (Text)
- `speaker_id` (String)
- `speaker_name` (String)
- `timestamp_start` / `timestamp_end` (String)
- `confidence_score` (Float: 0.0–1.0)
- `confidence_reason` (Text)
- `verification_status` (`SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTED`, `UNRESOLVED`)

### `EvidenceReference` (`evidence_references`)
- `id` (Integer PK)
- `meeting_id` (ForeignKey)
- `claim_id` (ForeignKey to `meeting_claims.id`)
- `segment_id` (Integer: refers to `transcript_segments.segment_index`)
- `relationship_type` (`SUPPORTS`, `CONTRADICTS`, `MODIFIES`, `CONFIRMS`, `RETRACTS`, `UPDATES`, `SUPERSEDES`, `DUPLICATES`, `REFERS_TO`)
- `similarity_score` (Float)
- `speaker_consistency` (Float)
- `temporal_consistency` (Float)
- `entity_consistency` (Float)
- `commitment_strength` (Float)
- `evidence_score` (Float: 0–100 Evidence Sufficiency Score)
- `quote_text` (Text)

### `ClaimRelationship` (`claim_relationships`)
- `source_claim_id` (String)
- `target_claim_id` (String)
- `relationship_type` (String)
- `temporal_order` (`BEFORE`, `AFTER`, `CONCURRENT`)
- `confidence_score` (Float)
- `notes` (Text)

---

## 2. Graph Semantics
Directed graph $G = (V, E)$ where vertices $V = V_{\text{claims}} \cup V_{\text{segments}}$ and edges $E = E_{\text{evidence}} \cup E_{\text{temporal}}$.
- $E_{\text{evidence}} \subseteq V_{\text{claims}} \times V_{\text{segments}}$ carries the multi-factor sufficiency score.
- $E_{\text{temporal}} \subseteq V_{\text{claims}} \times V_{\text{claims}}$ models conversational progression across turns.
