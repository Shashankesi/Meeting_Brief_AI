# Manuscript Submission Cover Letter (Submission v2)

**Date**: August 22, 2026  
**To**: Program Chairs and Senior Area Chairs, EMNLP / ACL Findings Track  
**Target Track**: Dialogue and Interactive Systems / Summarization Track  

**Title**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Authors**: [Author Names & Institutional Affiliations Placeholder]  
**Corresponding Author Email**: [Corresponding Author Email Placeholder]  

Dear Program Chairs and Senior Area Chairs,

We are pleased to submit our original research manuscript, titled **"Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction"**, for consideration for publication in the EMNLP / ACL Findings track (Long Paper).

### Summary of the Work & Contributions
Multi-party meeting summarization remains prone to factual hallucinations, task owner misattributions, and timeline inversions when early proposals are modified. In this work, we introduce an intermediate **Claim–Evidence–Temporal Verification Graph** that validates extracted assertions against verbatim transcript turns before executive brief synthesis. The architecture incorporates:
1. An 11-class information extraction taxonomy with negative suggestion filtering;
2. Bidirectional lexical citation grounding and multi-factor evidence sufficiency scoring ($S_{\text{comp}}$);
3. A multi-turn Finite State Machine (FSM) tracing decision evolution across proposal amendments;
4. Explicit contradiction and conflict status modeling (`OPEN` vs `RESOLVED`).

Through a controlled six-stage ablation study (A0 to A4b) and double-blind human evaluation on a cryptographically frozen benchmark, we demonstrate that the proposed architecture eliminates unsupported assertions (reducing hallucination rate from 20.0% to 0.0%) while achieving 1.000 Decision F1 and 0.880 Action Item F1 on the descriptive benchmark case ($N=5$). The system operates entirely locally on CPU hardware, ensuring complete enterprise data privacy.

### Declarations
- **Originality**: This manuscript represents original, unpublished work that is not currently under consideration elsewhere.
- **Double-Blind Review**: All author names, affiliations, and repository links have been fully anonymized.
- **Ethics & Privacy**: All conversational benchmark data is pseudonymized, and no third-party cloud speech services were used for audio ingestion.
- **Reproducibility**: Complete source code, dataset partition scripts, and environment specifications are provided in the supplementary material.

Thank you for your consideration of our manuscript.

Sincerely,

[Author Names Placeholder]  
[Department / Institution Placeholder]  
