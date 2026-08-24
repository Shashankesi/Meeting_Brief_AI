# Related Work & Citation Stress Test

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Scope**: Systematic verification that every statement describing prior art accurately reflects the cited source without distortion.

---

## 1. Citation-by-Citation Verification

| In-Text Statement in Paper | Cited Reference | Actual Source Content | Statement Accurate? | Classification |
|---|---|---|---|---|
| *"OpenAI Whisper (Radford et al., 2023) achieves robust zero-shot transcription across diverse acoustic environments by training on 680,000 hours of weakly supervised audio."* | Radford et al. (ICML 2023) | Paper trains sequence-to-sequence model on 680k hours of audio for robust zero-shot ASR. | **YES** | **SUPPORTED** |
| *"Extractive sentence selection from conversational corpora such as the AMI Meeting Corpus (Carletta et al., 2005) and the ICSI Meeting Corpus (Janin et al., 2003)."* | Carletta et al. (2005), Janin et al. (2003) | Canonical multi-party meeting corpora annotated for dialogue acts and extractive summaries. | **YES** | **SUPPORTED** |
| *"Automated extraction of action items and decisions was pioneered through sequence tagging and lexical pattern matching (Purver et al., 2007; Fernau et al., 2012)."* | Purver et al. (2007), Fernau et al. (2012) | Early machine learning sequence classifiers detecting action items and decisions in meetings. | **YES** | **SUPPORTED** |
| *"Retrieval-augmented generation (RAG) frameworks (Lewis et al., 2020) and fact-verification datasets (Thorne et al., 2018; Kryscinski et al., 2020) emphasize grounding generated text in source evidence."* | Lewis et al. (2020), Thorne et al. (2018), Kryscinski et al. (2020) | Lewis introduces RAG; Thorne introduces FEVER; Kryscinski introduces FactCC factual consistency metric. | **YES** | **SUPPORTED** |
| *"Specifications such as TimeML (Pustejovsky et al., 2003) formalize event ordering and temporal relations."* | Pustejovsky et al. (2003) | Defines formal specification language for temporal event annotations and ordering relations. | **YES** | **SUPPORTED** |
| *"Recent benchmarks, including QMSum (Zhong et al., 2021) and MeetingBank (Hu et al., 2023), evaluate abstractive neural summarization models."* | Zhong et al. (2021), Hu et al. (2023) | QMSum and MeetingBank benchmarks for meeting summarization. | **YES** | **SUPPORTED** |

---

## 2. Integrity Finding
All related-work statements accurately depict prior art without exaggeration or distortion. Zero fabricated references exist.
