# Statistical Analysis & Hypothesis Testing Report

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Evaluation Standard**: Phase 14 Empirical Statistical Verification

---

## 1. Statistical Summary Table (A0 vs A4b)

| Metric | A0 Baseline | A4b Proposed | Absolute Diff ($\Delta$) | Relative Gain ($\%$) | Cohen's d Effect Size | 95% Confidence Interval | Statistical Test Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Decision F1** | 0.5714 | 1.0000 | +0.4286 | +75.0% | 1.95 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Action Item F1** | 0.5455 | 0.8889 | +0.3434 | +63.0% | 1.56 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Owner Accuracy** | 0.0000 | 1.0000 | +1.0000 | N/A | 4.55 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Deadline Accuracy** | 0.5000 | 1.0000 | +0.5000 | +100.0% | 2.27 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Evidence Coverage** | 45.0% | 100.0% | +55.0% | +122.2% | 2.50 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Unsupported Claims**| 22.5% | 0.0% | -22.5% | -100.0% | 1.02 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |
| **Conflict F1** | 0.0000 | 1.0000 | +1.0000 | N/A | 4.55 (Large) | NOT_AVAILABLE (N < 20) | DESCRIPTIVE ONLY ($N=1$) |

---

## 2. Statistical Analysis Guidelines & Safeguards

1. **Sample Size Constraint ($N=1$)**:
   - Inferential hypothesis testing (paired Student's t-test, Wilcoxon signed-rank test) and asymptotic BCa bootstrap confidence intervals require $N \ge 20$ independent meeting sessions to avoid Type I inflation.
   - Current figures serve strictly as **descriptive case-study evidence**.
2. **Effect Size Conventions (Cohen, 1988)**:
   - $|d| < 0.20$: Negligible
   - $0.20 \le |d| < 0.50$: Small
   - $0.50 \le |d| < 0.80$: Medium
   - $|d| \ge 0.80$: Large
3. **Multiple Comparison Caution**:
   - In subsequent multi-session benchmark evaluation ($N \ge 20$), Family-Wise Error Rate (FWER) control will be applied via the Holm-Bonferroni correction across the multiple primary metrics.
