# Threats to Validity & Methodological Constraints

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Evaluation Standard**: Phase 13 Comprehensive Methodological Review

---

## 1. Internal Validity Threats

1. **Small Sample Size ($N=1$ Case Study)**:
   - The current gold-standard benchmark comprises a single verified multi-party engineering sync ($N=1$). Consequently, all reported performance figures serve strictly as descriptive case study results and cannot substantiate claims of statistical significance or generalizability.
2. **Annotator Subjectivity & Interpretation**:
   - Differentiating subtle conversational nuances (e.g., distinguishing a strong personal recommendation from collective tentative consensus) involves annotator judgment. Without widespread multi-annotator replication across all sessions, individual labeling variance remains.
3. **Annotation Disagreements**:
   - In ambiguous conversational turns, independent annotators may disagree on entity boundaries or status classifications. While an adjudication protocol is implemented, reviewer judgments may introduce secondary bias.
4. **Transcription Noise & Acoustic Variance**:
   - Automatic speech recognition (Whisper) word error rates in noisy environments, overlapping speech, or heavy accents may propagate downstream errors into claim extraction and entity attribution.
5. **External LLM Nondeterminism**:
   - When external LLMs (e.g., Gemini, OpenAI, Anthropic) are enabled for generative extraction, sampling temperature and server-side model version revisions can introduce minor non-deterministic variance across repeated invocations.
6. **Limited Decision-Evolution & Conflict Examples**:
   - High-density deliberative meetings containing multiple multi-turn reversals and explicit deadlocked conflicts are relatively rare in standard corporate standups, constraining the diversity of complex edge-case evaluations.

---

## 2. External Validity Threats

7. **Domain Bias**:
   - The initial benchmark is concentrated on software engineering architecture syncs. Performance characteristics may differ substantially in legal depositions, medical consultations, academic lectures, or executive board meetings.
8. **Speaker-Count Bias**:
   - The initial meeting involves 3 clearly identified participants. Highly congested meetings with 8+ participants, rapid turn-taking, and frequent interruptions present steeper diarization and attribution challenges.
9. **Meeting-Length Bias**:
   - Current testing evaluates sessions under 15 minutes. Long-duration multi-hour symposia require aggressive chunking and state-space management to prevent context exhaustion.

---

## 3. Construct & Conclusion Validity Threats

10. **Dataset Leakage & Prompt Snooping**:
    - Optimizing prompt templates or calibrating evidence sufficiency thresholds directly against the TEST benchmark causes artificial metric inflation. To mitigate this, threshold tuning is strictly prohibited on TEST meetings, and automated cross-split leakage detectors are enforced.
11. **Evaluation Matching Granularity**:
    - Semantic overlap thresholds ($\theta \ge 0.35$) and exact-match attribute constraints balance precision against paraphrase tolerance. Strict matching may penalize valid semantic paraphrases, whereas excessively lenient matching could overlook subtle factual deviations.

