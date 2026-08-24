# Comprehensive Research Limitations & Threats to Validity

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Dataset Version**: v1.0.0 | **Current Sample Size**: $N=1$ Case Study

---

## 1. Primary Empirical Limitations

1. **Sample Size Constraint ($N=1$)**:
   - The current quantitative findings represent an authentic descriptive pilot case study. Statistical significance, asymptotic confidence intervals, and broad generalizability cannot be claimed until the minimum target of $N \ge 20$ independent real meetings is populated.
2. **Domain Coverage Bias**:
   - The current verified session represents a software engineering architectural sync (database migration & API design). Performance in other conversational domains (medical consultations, board meetings, legal arbitrations, brainstorming sessions) remains to be empirically evaluated.
3. **Speaker Count & Acoustic Variance**:
   - The current corpus session features 3 distinct adult speakers in an acoustic environment without severe background babble or overlapping crosstalk. Robustness to heavy overlap, accented non-native speech, and large groups ($>6$ speakers) requires further validation.
4. **Single-Annotator Ground Truth Baseline**:
   - While the multi-annotator blinding and reviewer adjudication infrastructure is fully functional, the current gold-standard benchmark was established by a single certified annotator. Multi-annotator Cohen's $\kappa$ agreement scores require double-annotated meeting sessions.
5. **ASR Error Propagation**:
   - The pipeline relies on upstream speech recognition (Whisper). Transcription errors in specialized technical jargon or acronyms could degrade downstream semantic graph construction.
6. **LLM Nondeterminism**:
   - While temperature is set to $0.0$ for deterministic generation, variations in underlying model weights across vendor API updates could introduce minor lexical drift.
