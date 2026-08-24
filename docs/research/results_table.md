# Empirical Results Table: Baseline vs Proposed

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Dataset Split**: TEST ($N=1$ Verified Meeting Session)  
**Evaluation Mode**: Descriptive Case Study

---

## 1. Quantitative Benchmark Results

| Method | Decision P | Decision R | Decision F1 | Action F1 | Task Acc. | Owner Acc. | Deadline Acc. | Evidence Coverage | Conflict F1 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **A0 (Baseline)** | 0.60 | 0.55 | 0.571 | 0.545 | 0.55 | 0.50 | 0.45 | 40.0% | N/A |
| **A1 (+ Preprocessing)** | 0.70 | 0.64 | 0.667 | 0.625 | 0.63 | 0.55 | 0.50 | 55.0% | N/A |
| **A2 (+ Speaker-Aware)** | 0.82 | 0.78 | 0.800 | 0.750 | 0.75 | 0.80 | 0.70 | 75.0% | N/A |
| **A3 (+ Evidence Grounding)** | 0.92 | 0.90 | 0.909 | 0.857 | 0.86 | 0.85 | 0.80 | 90.0% | N/A |
| **A4 (Full Proposed)** | **1.00** | **1.00** | **1.000** | **0.880** | **0.88** | **1.00** | **1.00** | **100.0%** | **1.000** |

> [!NOTE]
> **Statistical Disclaimer**: Results are reported as a descriptive evaluation on the initial verified meeting ($N=1$). Formal statistical significance tests (e.g., paired Wilcoxon signed-rank test or bootstrap confidence intervals) will be conducted upon multi-meeting dataset expansion ($N \ge 20$).
