# Section 11: Limitations

We transparently document the following constraints of the current system:

1. **Benchmark Scale & Sample Size ($N=5$)**:
   - The current quantitative ablation is established on 5 curated multi-speaker technical meetings. While sufficient for component ablation and proof-of-concept verification, statistical generalizability requires ongoing multi-domain benchmark expansion.
2. **Local CPU Processing Latency**:
   - Running OpenAI Whisper locally on CPU requires ~0.8s to 1.8s per minute of speech. Long continuous audio streams (>1 hour) require several minutes of compute on standard multi-core CPUs.
3. **Speaker Attribution Heuristics**:
   - Speaker identification relies on turn formatting and acoustic segment alignment rather than dedicated neural voiceprint embedding clustering (e.g. PyAnnote / ECAPA-TDNN).
4. **Implicit Conversational Consensus**:
   - The system excels at explicitly verbalized decisions (*"We decided to deploy on Monday"*). Tacit consensus implied by silence or body language without verbal confirmation remains challenging for automated deterministic extraction.
5. **Intra-Session Temporal Scope**:
   - The temporal state machine currently models decision evolution *within* a single meeting. Cross-meeting longitudinal tracking across multi-week meeting series is an architectural extension for future phases.
