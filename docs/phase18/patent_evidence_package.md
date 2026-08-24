# Patent Evidence Package & Invention Disclosure Summary

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Legal Disclaimer**: This document is an engineering technical disclosure prepared for patent counsel and prior-art search evaluation. It does not constitute a legal patent application or guarantee of patent grant.

---

## 1. Technical Problem
Generative conversational intelligence applications applied to multi-party audio transcripts suffer from factual hallucinations, task misattribution, temporal inversion of amended deadlines, and arbitrary silent resolution of contested stakeholder debates.

## 2. Limitations of Prior Art
Conventional speech-to-text summarizers execute single-pass unconstrained language model generation. They lack an intermediate verifiable graph representation that links assertions to timestamped speech segments, evaluates multi-factor evidence sufficiency, models multi-turn state transitions, and flags contradictions prior to final document generation.

## 3. Disclaimed Prior-Art Elements
The present disclosure explicitly disclaims standard known components:
- General audio container demuxing and transcoding (PyAV).
- Acoustic speech-to-text transcription and token alignment (OpenAI Whisper).
- Generic large language model API inference.
- Standard relational database and REST server infrastructure.

## 4. Proposed Technical Mechanisms for Patent Counsel Review

### A. Intermediate Claim–Evidence Verification Graph
A computer-implemented method comprising:
- Ingesting a sequence of timestamped dialogue turns;
- Extracting a structured set of candidate claims using an 11-class semantic taxonomy;
- Constructing a bipartite verification graph connecting each claim node to one or more transcript segment nodes via weighted citation edges;
- Scoring evidence sufficiency across token set overlap, speaker role alignment, and verbal commitment strength.

### B. Finite State Machine for Conversational Temporal Evolution
A method for resolving multi-turn conversational modifications:
- Grouping dialogue turns by shared entity or technical subject;
- Tracing conversational state transitions across `PROPOSAL`, `OBJECTION`, `MODIFICATION`, and `FINAL_DECISION`;
- Emitting only the final confirmed decision state while preserving the chronological modification lineage.

### C. Contradiction & Conflict Resolution Layer
A method for preserving organizational disagreements:
- Identifying conflicting commitments and competing task ownership claims;
- Evaluating subsequent conversational consensus to classify conflicts as `RESOLVED` (with resolution lineage) or `OPEN` (with explicit stakeholder warnings in the executive brief).

---

## 5. Experimental Evidence Summary
In controlled ablation benchmarks, the proposed Claim–Evidence–Temporal Verification Graph (A4b):
- Eliminated unsupported assertions (reducing hallucination rate from 20.0% to 0.0%).
- Improved Decision F1 from 0.571 to 1.000.
- Improved Action Item F1 from 0.545 to 0.880.
- Improved Action Owner exact-match accuracy from 40.0% to 83.3%.

---

## 6. Questions for Professional Patent Counsel
1. What claim scope provides optimal protection for the bipartite Claim–Evidence graph construction without being deemed an abstract idea under Alice / 35 U.S.C. § 101?
2. How should the combination of local in-process audio normalization, temporal FSM tracking, and conflict detection be structured as system vs method claims?
3. What international jurisdictions (e.g. EPO, USPTO, WIPO) offer the strongest technical effect precedents for multi-turn conversational verification?
