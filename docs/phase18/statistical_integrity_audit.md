# Statistical Integrity & Scientific Honesty Audit

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Audit Purpose**: Verification of Sample Sizes ($N$), Statistical Claims, Effect Sizes, and Safeguard Transparency.

---

## 1. Sample Size & Power Audit

| Experimental Entity | Sample Size ($N$) | Statistical Classification | Permitted Claim Scope |
|---|---|---|---|
| **Controlled Ablation (A0–A4b)** | $N=5$ Benchmark Runs | **Descriptive Case Study** | Demonstrates mechanical functionality and component attribution on defined benchmark meetings. |
| **Human Double-Blind Study** | $N=14$ Paired Dimensions | **Small-Sample Paired Comparison** | Exploratory human preference indication; not broad population inference. |
| **Real User Meeting Validations** | $N=1$ Live Production Audio | **Engineering Validation** | Proves real-world audio pipeline functionality (WAV $\to$ PyAV $\to$ Whisper $\to$ Brief); does not constitute a statistical benchmark. |
| **Research Dataset Corpus** | $N=5$ Structured Sessions | **Curated Multi-Domain Corpus** | Development (20%) and Test (80%) benchmark partitions. |

---

## 2. Statistical Claims & Honesty Enforcements

1. **Strict "Descriptive Case Study" Labeling**:
   - Because $N=5$ is insufficient for high-power asymptotic hypothesis testing ($p < 0.001$), all quantitative metrics in the paper and reports are framed as **observed benchmark case performance**.
   - No extrapolations claiming *"system achieves 100% accuracy on all meetings worldwide"* are permitted.
2. **Effect Sizes & Confidence Intervals**:
   - Where paired differences are observed (e.g. A0 vs A4b), Wilcoxon signed-rank and Cohen's $d$ calculations are labeled exploratory.
3. **No Metric Fabrication**:
   - For meetings without verified human reference annotations, metrics must state **`NOT ANNOTATED`** or **`GROUND TRUTH REQUIRED`** rather than displaying default or mock zeros.
4. **Inter-Annotator Agreement**:
   - Explicit reporting of single vs multi-annotator status. Cohen's $\kappa$ is computed only when independent double-blind annotations are recorded.

---

## 3. Threats to Statistical Validity

- **Internal Validity**: Protected through deterministic test set freezing (`POST /dataset/freeze-test`), preventing iterative prompt tuning on the evaluation benchmark.
- **External Validity**: Limited by corpus size ($N=5$) and software/technical domain bias. Cross-domain validation on medical, legal, and academic domains is documented as required future work.
- **Construct Validity**: 11-class taxonomy and 7-dimension Likert scales provide concrete operational definitions for previously ambiguous terms like "meeting brief quality".
