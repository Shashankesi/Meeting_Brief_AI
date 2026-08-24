# Simulated Peer Review — Reviewer #1

**Review Focus**: Research Methodology, Dataset Scale, Experimental Controls & Statistical Rigor  
**Reviewer Expertise**: Dialogue Systems Evaluation & Benchmarking (ACL / EMNLP Senior Reviewer)  

---

### 1. Summary of the Work
The paper proposes an end-to-end evidence-grounded meeting summarization system that couples local ASR (OpenAI Whisper) with an 11-class taxonomy extractor, an intermediate Claim–Evidence bipartite graph, a multi-turn Finite State Machine for decision evolution, and an explicit conflict detector. The authors evaluate their approach on a 6-stage ablation (A0 to A4b) and report substantial reductions in hallucination rates alongside double-blind human Likert assessments.

---

### 2. Strengths
- **Rigorous Ablation Matrix**: The decomposition across A0 $\to$ A4b clearly isolates the individual gains from text normalization, speaker turn attribution, lexical grounding, and temporal FSM modeling.
- **Evaluation Integrity**: The authors deserve praise for transparently labeling the evaluation as a "descriptive case study" and acknowledging the small benchmark scale ($N=5$) rather than overclaiming broad population significance.
- **Reproducibility Controls**: Freezing the test set (`POST /dataset/freeze-test`), fixing deterministic seeds ($42$), and providing complete algorithms and prompts enables full reproducibility.

---

### 3. Major Weaknesses & Concerns
- **Small Benchmark Dataset Scale ($N=5$)**: While the 6-stage ablation provides mechanical component attribution, an evaluation corpus of 5 curated technical meetings (120+ turns) cannot establish broad statistical generalizability across diverse commercial domains (e.g. medical or legal dialogues).
- **Lexical Overlap Sensitivity**: The evidence grounding formula relies on lexical token intersection ($\theta \ge 0.35$). In conversational transcripts with extreme paraphrasing or non-standard syntax, lexical overlap might yield false negatives (rejecting valid claims).

---

### 4. Minor Weaknesses
- In Table 1, it would be beneficial to explicitly list precision and recall alongside F1 for every configuration to show whether the FSM gains originate from precision or recall improvements.
- The human evaluation rating pool ($N=14$ ratings across 7 dimensions) is relatively small; paired statistical tests (e.g. Wilcoxon signed-rank test) should be clarified in future revisions.

---

### 5. Questions for the Authors
1. How does the system handle colloquial phrases where an agreement is expressed through indirect idioms or non-verbal consensus?
2. What is the impact of varying the evidence threshold $\theta$ between $0.20$ and $0.50$ on precision vs. recall?

---

### 6. Recommendation & Score
- **Overall Recommendation**: **Weak Accept (Borderline to Accept)**
- **Confidence**: 4 / 5
- **Verdict**: A well-engineered and methodologically honest systems paper. The architectural insights and ablation rigor are solid, provided the authors maintain their conservative descriptive framing regarding dataset scale.
