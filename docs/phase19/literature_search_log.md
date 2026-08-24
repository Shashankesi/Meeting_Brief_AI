# Literature Search Log & Quality Classification

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Scope**: Systematic search across ACL Anthology, IEEE Xplore, NeurIPS, ICML, NAACL, EMNLP, and Interspeech.

---

## 1. Search Query Executions

| Query ID | Database / Repository | Search Query | Date | Results Reviewed | Selected Sources | Inclusion Criteria |
|---|---|---|---|---|---|---|
| **LIT-Q1** | ACL Anthology | `"meeting summarization" AND "action items"` | 2026-08-22 | 45 | Purver et al. (2007), Zhong et al. (2021) | Peer-reviewed action item extraction in multi-party dialogue. |
| **LIT-Q2** | Interspeech Archive | `"decision detection" AND "meeting dialogue"` | 2026-08-22 | 28 | Fernau et al. (2012) | Contextual feature modeling for meeting decisions. |
| **LIT-Q3** | NeurIPS / ICML | `"speech recognition" AND "weak supervision"` | 2026-08-22 | 60 | Radford et al. (2023) | Whisper foundation speech-to-text architecture. |
| **LIT-Q4** | NAACL / EMNLP | `"factual consistency" OR "hallucination summarization"` | 2026-08-22 | 52 | Kryscinski et al. (2020), Thorne et al. (2018) | Standard metrics and benchmarks for factual consistency. |
| **LIT-Q5** | NeurIPS / ACL | `"retrieval augmented generation" AND "grounding"` | 2026-08-22 | 85 | Lewis et al. (2020) | Canonical RAG formulation for evidence grounding comparison. |
| **LIT-Q6** | EMNLP | `"meeting dataset" OR "meeting benchmark"` | 2026-08-22 | 34 | Hu et al. (2023), Carletta et al. (2005) | Gold standard meeting benchmark datasets. |
| **LIT-Q7** | AAAI / Stanford | `"TimeML" OR "temporal event extraction"` | 2026-08-22 | 19 | Pustejovsky et al. (2003) | Event ordering and temporal state specification. |

---

## 2. Source Quality Tier Classification

- **Tier A (Peer-Reviewed Primary Research)**:
  - Radford et al. (ICML 2023)
  - Thorne et al. (NAACL 2018)
  - Kryscinski et al. (EMNLP 2020)
  - Lewis et al. (NeurIPS 2020)
  - Zhong et al. (NAACL 2021)
  - Hu et al. (EMNLP 2023)
  - Purver et al. (SIGdial 2007)
  - Fernau et al. (Interspeech 2012)
- **Tier B (Established Corpus / Specification)**:
  - Carletta et al. (AMI Meeting Corpus, 2005)
  - Janin et al. (ICSI Meeting Corpus, 2003)
  - Pustejovsky et al. (TimeML Specification, 2003)
- **Tier C / D (Patent / Preprints)**:
  - Official USPTO patent grant specifications (PAT-01 to PAT-05)
- **Excluded Sources**:
  - Non-peer-reviewed blog posts, commercial marketing whitepapers, unvetted GitHub repositories.
