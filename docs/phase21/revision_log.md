# Paper Revision Log (Transition from v1 to v2)

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Document**: Revision Tracking Log for `paper_final_v2.md`  

---

## 1. Revision Actions Matrix

| Issue ID | Priority | Reviewer Source | Description of Revision | Affected Section | Status |
|---|---|---|---|---|---|
| **REV-01** | **P0** | Reviewer 1 & Meta-Review | Explicitly reinforced the descriptive benchmark case study disclaimer ($N=5$) in Abstract, Results, and Limitations. | Abstract, Sec 5, Sec 7, Sec 8 | **APPLIED IN V2** |
| **REV-02** | **P1** | Reviewer 3 | Added discussion comparing lexical token overlap with neural cross-encoder NLI models (deterministic execution, zero hallucination, CPU latency). | Sec 3.3 (Methodology) | **APPLIED IN V2** |
| **REV-03** | **P1** | Reviewer 3 | Added explicit conceptual connection between our multi-party FSM and classical Dialogue State Tracking (DST). | Sec 2.6 (Related Work) | **APPLIED IN V2** |
| **REV-04** | **P1** | Reviewer 2 | Clarified the operational boundary between acoustic segment heuristics and dedicated neural diarization (ECAPA-TDNN). | Sec 8.1 (Limitations) | **APPLIED IN V2** |
| **REV-05** | **P2** | Reviewer 2 & Meta-Review | Mentioned edge quantization (INT8) and ONNX runtime optimization in Future Work. | Sec 8.2 (Future Work) | **APPLIED IN V2** |
| **REV-06** | **P0** | Reviewer 1 | Retained Table 1 full precision and recall breakdown alongside F1 for every ablation stage. | Sec 7.1 (Results) | **APPLIED IN V2** |

---

## 2. Integrity Confirmation
- No experimental metrics or benchmark results were modified.
- All revisions enhance scientific clarity, methodological transparency, and defense robustness.
