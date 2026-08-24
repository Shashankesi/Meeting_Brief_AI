# Meta-Review & Synthesis of Peer Reviews

**Target Track**: ACL / EMNLP Long Paper (Dialogue & Summarization Systems)  
**Meta-Reviewer / Senior Area Chair Synthesis**  

---

## 1. Overall Recommendation
- **Consensus Verdict**: **ACCEPT (Weak Accept / Accept)**
- **Average Score**: 4.0 / 5.0 (Reviewer 1: 3.5, Reviewer 2: 4.5, Reviewer 3: 4.0)
- **Primary Strength**: High engineering rigor, clear three-tier architecture, transparent ablation matrix, and scientifically honest framing.
- **Primary Risk / Weakness**: Small evaluation dataset scale ($N=5$ technical meetings) and dependency on lexical token overlap for evidence thresholding.

---

## 2. Categorized Synthesis of Reviewer Feedback

### A. Critical Issues (Must Address in Revision v2)
1. **Dataset Scale Clarification**: Ensure that every mention of quantitative gains (1.000 Decision F1, 0.0% unsupported rate) is explicitly accompanied by the descriptive benchmark disclaimer ($N=5$) to preempt reviewer skepticism regarding statistical generalization.
2. **Lexical Overlap Justification**: Clarify in Methodology (Section 3.3) why lexical token overlap was prioritized over neural cross-encoder NLI models (namely: deterministic execution, zero hallucination risk, and ultra-fast local CPU latency).

### B. Major Issues (Strongly Recommended)
3. **Dialogue State Tracking (DST) Connection**: Add a brief discussion in Related Work (Section 2.6) linking our FSM to classical dialogue state tracking and discourse transitions.
4. **Speaker Attribution Nuance**: Clarify in Limitations (Section 8.1) the operational boundary between acoustic segment heuristics and dedicated neural voiceprint embeddings (e.g. ECAPA-TDNN).

### C. Minor Issues (Clarity & Polish)
5. **Table 1 Metric Completeness**: Ensure Precision and Recall are displayed alongside F1 in all ablation tables.
6. **INT8 & Quantization Note**: Mention edge quantization and ONNX runtime optimization in Future Work.

---

## 3. Actionable Revision Plan (Leading to `paper_final_v2.md`)
- **P0**: Ensure strict consistency on the $N=5$ descriptive case scope in Abstract, Introduction, Results, and Conclusion.
- **P1**: Integrate the lexical vs neural NLI design rationale in Section 3.3 and DST discussion in Section 2.6.
- **P2**: Refine Future Work with explicit references to neural diarization and multi-domain expansion.
