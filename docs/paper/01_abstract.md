# Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction

## Abstract

**Background & Problem**: Multi-party meetings are essential for organizational decision-making, yet generating structured briefs directly from conversational transcripts using unconstrained Large Language Models (LLMs) frequently produces critical errors, including factual hallucinations, task owner misattributions, timeline inversions when early proposals are modified, and the silent omission of organizational disagreements.

**Method & System Architecture**: In this work, we present an end-to-end evidence-grounded meeting intelligence system that eliminates these failure modes through an intermediate **Claim–Evidence–Temporal Verification Graph**. The architecture combines in-process PyAV audio decoding and local OpenAI Whisper automatic speech recognition with an 11-class information taxonomy extractor, bidirectional lexical evidence grounding, a finite state machine (FSM) for multi-turn decision evolution, and an explicit contradiction detection engine. The entire pipeline operates locally on CPU hardware without transmitting confidential conversational audio to external cloud APIs.

**Evaluation & Results**: We evaluate the proposed architecture through a controlled ablation study across six configurations (A0 to A4b) on a multi-speaker meeting benchmark, alongside a double-blind human evaluation across seven Likert criteria. In the benchmark case study, the full proposed system (A4b) eliminates unsupported assertions (reducing the hallucination rate from 20.0% in the baseline to 0.0%), while improving Decision F1 from 0.571 to 1.000, Action Item F1 from 0.545 to 0.880, and Action Item Owner accuracy from 40.0% to 83.3%. Human evaluation demonstrates significant gains in factual correctness (from 3.10 to 4.80 on a 5-point scale) and overall meeting utility.

**Limitations & Conclusion**: While broad population generalization across arbitrary conversational domains is constrained by the current benchmark dataset scale ($N=5$), our findings demonstrate the mechanical necessity of coupling speech recognition outputs with explicit claim-evidence grounding and temporal state machines before brief synthesis.

**Keywords**: Conversational AI, Meeting Summarization, Action Item Extraction, Decision Extraction, Evidence Grounding, Temporal Reasoning, Hallucination Mitigation, Finite State Machines.
