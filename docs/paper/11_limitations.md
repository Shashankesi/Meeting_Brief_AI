# Section 10: Limitations

1. **Dataset Scale**: The benchmark evaluation is conducted across 5 curated technical sessions. Expanding the corpus to hundreds of multi-domain meetings with multiple annotators is planned for future work.
2. **Local CPU Compute Latency**: Whisper CPU transcription requires ~0.8s–1.8s per minute of audio. Processing multi-hour continuous audio streams on CPU remains compute-intensive.
3. **Speaker Attribution Heuristics**: Speaker identification relies on turn formatting and acoustic segment alignment rather than dedicated neural voice embedding clustering.
4. **Implicit Conversational Semantics**: Tacit consensus and implicit decisions made without verbal confirmation remain challenging for automated deterministic extraction.
