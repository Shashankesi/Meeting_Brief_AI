# Feature-by-Feature Architectural Differentiation Matrix

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Verification Graph  
**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Scope**: 15-Feature Systematic Technical Comparison across Prior Art and Proposed System.

---

## 1. Feature Differentiation Table

| # | System Feature | Direct LLM (e.g. A0) | Classic Meeting NER (REF-04/05) | Dense RAG (REF-08) | Commercial Meeting AI (PAT-01/02/04) | Proposed System (Meeting Brief AI / A4b) | Supporting Citation Evidence |
|---|---|---|---|---|---|---|---|
| **1** | **Audio Transcription** | Not Found | Not Found | Not Found | Supported | **Supported** | PyAV C-bindings + Local OpenAI Whisper CPU singleton |
| **2** | **Speaker Attribution** | Not Found | Supported | Partially Supported | Supported | **Supported** | Dialogue turn segmentation preserving speaker roles |
| **3** | **11-Class Taxonomy Extraction** | Not Found | Partially Supported | Not Found | Partially Supported | **Supported** | Formal taxonomy with negative heuristic filtering |
| **4** | **Decision Extraction** | Partially Supported | Supported | Not Found | Supported | **Supported** | Contextual decision detection filtering tentative suggestions |
| **5** | **Action Item Extraction** | Partially Supported | Supported | Not Found | Supported | **Supported** | Extracts Task, Owner, and Deadline with fallback guards |
| **6** | **Evidence Linking** | Not Found | Not Found | Partially Supported | Partially Supported | **Supported** | Verbatim transcript segment indices and quote anchors |
| **7** | **Claim–Evidence Bipartite Graph** | Not Found | Not Found | Not Found | Not Found | **Supported** | Bipartite graph connecting claims to transcript nodes |
| **8** | **Evidence Sufficiency Scoring** | Not Found | Not Found | Partially Supported | Not Found | **Supported** | Composite formula: $0.50 S_{\text{tok}} + 0.30 S_{\text{spk}} + 0.20 S_{\text{com}}$ |
| **9** | **Temporal Reasoning** | Not Found | Not Found | Not Found | Partially Supported | **Supported** | Monotonic turn timestamp alignment and sequencing |
| **10**| **Decision Evolution FSM** | Not Found | Not Found | Not Found | Not Found | **Supported** | `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION` |
| **11**| **Action Lineage Evolution** | Not Found | Not Found | Not Found | Partially Supported | **Supported** | Chronological tracking of amended deadlines and owners |
| **12**| **Conflict Detection** | Not Found | Not Found | Not Found | Not Found | **Supported** | Identifies contradictory deadlines and contested tasks |
| **13**| **Conflict Resolution Status** | Not Found | Not Found | Not Found | Not Found | **Supported** | Explicit `OPEN` vs `RESOLVED` state tracking |
| **14**| **Claim Verification Layer** | Not Found | Not Found | Partially Supported | Not Found | **Supported** | Filters ungrounded claims; flags `"Evidence unavailable"` |
| **15**| **Evidence-Grounded Brief Synthesis**| Not Found | Not Found | Partially Supported | Partially Supported | **Supported** | Synthesis strictly constrained to verified graph facts |

---

## 2. Legend & Classification Criteria
- **Supported**: Full technical implementation disclosed in publication/patent and verified in codebase.
- **Partially Supported**: Elementary variant present (e.g. flat text retrieval or generic action tagging).
- **Not Found**: Feature absent from reference disclosures and baseline implementations.
- **Unknown**: Insufficient data in public domain.
