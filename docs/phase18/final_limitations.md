# Final System & Research Limitations

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Scope**: Transparent Technical, Methodological, and Operational Constraints.

---

## 1. Dataset & Statistical Limitations

1. **Benchmark Corpus Scale ($N=5$)**:
   - The current frozen benchmark consists of 5 curated multi-speaker technical meetings.
   - While sufficient for controlled component ablation (A0 $\to$ A4b) and qualitative demonstration, broad statistical generalization across diverse commercial domains requires scaling to hundreds of annotated sessions.
2. **Domain Focus**:
   - The primary corpus reflects software engineering, architecture syncs, and project management meetings. Performance in specialized jargon-heavy domains (e.g. clinical consultations, legal courtroom proceedings) has not been benchmarked.
3. **Annotator Pool Size**:
   - Ground-truth reference annotations were created under a structured protocol with single-annotator primary labeling and lead-reviewer adjudication. Multi-annotator Cohen's $\kappa$ evaluation across dozens of independent human annotators remains future work.

---

## 2. Audio & Speech Processing Constraints

1. **Local CPU Processing Latency**:
   - Running OpenAI Whisper `tiny` or `base` models locally on CPU takes approximately 0.8s to 1.8s per minute of speech. Long meetings (30+ minutes) require several minutes of continuous CPU compute.
2. **Acoustic & Transcription Noise**:
   - While PyAV and Whisper robustly process common audio containers, heavy background noise, severe cross-talk (overlapping speakers talking simultaneously), or strong non-native accents can degrade Whisper's transcription fidelity, propagating downstream to extraction.
3. **Speaker Attribution vs Neural Diarization**:
   - The system utilizes timestamp-aligned acoustic turn segmentation and dialogue parsing. It does not incorporate a dedicated neural voiceprint embedding clustering model (e.g. PyAnnote / ECAPA-TDNN).

---

## 3. Natural Language & Temporal Reasoning Constraints

1. **Implicit Decisions & Implicit Actions**:
   - The system excels at explicitly stated decisions and commitments (*"We decided to..."*, *"I will update..."*). Implicit decisions implied by silence or shared context without explicit verbal consensus are harder to detect deterministically.
2. **Cross-Meeting Long-Horizon Evolution**:
   - The temporal engine currently tracks multi-turn evolution *within* a single meeting session. Tracking decision mutations across a sequence of distinct weekly meetings is an architectural extension for future phases.
3. **LLM Provider Variance**:
   - While the offline deterministic heuristic engine provides 100% reproducible results, optional cloud LLM providers (Gemini, OpenAI, Claude) are subject to external API rate limits, non-deterministic sampling, and provider availability.
