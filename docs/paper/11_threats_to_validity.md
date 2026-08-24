# Section 10: Threats to Validity

## 10.1 Internal Validity
- **Test Set Leakage**: To prevent prompt tuning or heuristic pattern overfitting from contaminating evaluation benchmarks, the test split (80%) is cryptographically frozen (`POST /dataset/freeze-test`), preventing retroactive annotation modifications.
- **LLM Non-Determinism**: For LLM-backed baseline runs, sampling temperature is locked to $0.0$, and the default offline heuristic engine provides 100% deterministic, reproducible outputs.

## 10.2 External Validity & Generalizability
- **Sample Size ($N=5$)**: The benchmark evaluation corpus consists of 5 curated technical sessions (120+ structured turns). While sufficient for mechanical component attribution (A0 $\to$ A4b) and descriptive case study analysis, broad statistical generalization to unconstrained enterprise environments requires larger corpora.
- **Domain Bias**: The primary dataset reflects software engineering sprint reviews, architecture syncs, and DevOps discussions. Performance on legal, medical, or political dialogues with specialized vernacular has not been benchmarked.

## 10.3 Construct Validity
- **Operational Definitions**: Factual consistency, evidence grounding, and temporal evolution are formally operationalized through quantitative metrics (Evidence Coverage Rate, Unsupported Claim Rate, Attribute Exact-Match Accuracy) alongside a double-blind 7-dimension Likert scale.
- **Annotation Subjectivity**: Human reference annotations were produced under a strict 11-class protocol requiring exact segment IDs and quotes, with Cohen's $\kappa$ agreement tracking and reviewer adjudication.

## 10.4 Conclusion & Technical Validity
- **Acoustic & Transcription Noise**: Heavy background noise, non-native accents, or simultaneous speech overlap can degrade Whisper's initial transcription accuracy, introducing upstream errors before the extraction layer.
- **Hardware & Latency Constraints**: Whisper CPU transcription requires ~0.8s to 1.8s per minute of speech. Multi-hour recordings require batch queuing on consumer hardware.
