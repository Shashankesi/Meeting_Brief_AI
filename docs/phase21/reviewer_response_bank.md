# Author Response Bank & Reviewer Defense Q&A

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Scope**: Prepared scientific responses for likely peer-review inquiries.

---

### Q1: Why is this not simply OpenAI Whisper + a standard LLM prompt?
**Response**: As demonstrated in our A0 baseline, direct prompting of LLMs on raw speech transcripts produces a 20.0% unsupported hallucination rate, a 60.0% owner misattribution rate, and inverts chronological timelines on negotiated decisions. Our system introduces an intermediate Claim–Evidence–Temporal Verification Graph that enforces an 11-class taxonomy, calculates multi-factor evidence sufficiency, models multi-turn decision evolution, and preserves explicit conflict states before brief generation.

### Q2: What is the core research contribution?
**Response**: The core contribution is the intermediate verification graph architecture that mechanistically bridges the gap between unstructured ASR tokens and executive briefs. We formalize how conversational turn attribution, lexical citation grounding, and temporal finite state machines work synergistically to eliminate ungrounded commitments and obsolete proposals.

### Q3: Why is lexical evidence grounding needed?
**Response**: In high-stakes organizational environments, every recorded decision and action item must be auditable against verbatim statements. Lexical grounding anchors every candidate claim to exact transcript turns with timestamp intervals, converting ungrounded generative assertions into transparent `"Evidence unavailable"` disclosures.

### Q4: Why is temporal reasoning necessary?
**Response**: Real meetings are iterative negotiations. An initial proposal is frequently objected to and modified before final consensus is reached. Treating a meeting as a static bag of words captures obsolete provisional ideas; our FSM traces the lifecycle (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`) to commit only the finalized consensus.

### Q5: Why is conflict detection necessary?
**Response**: Standard summarization systems smooth over disagreements, arbitrarily presenting one viewpoint as consensus. In engineering governance, unresolved architectural debates or competing deadline estimates are critical operational signals that must be preserved as `OPEN` conflict objects.

### Q6: Why use an intermediate graph representation?
**Response**: A bipartite graph explicitly models the relational bindings between high-level claims and raw conversational evidence nodes. This decouples semantic information extraction from factual verification and allows composite sufficiency scoring ($S_{\text{comp}}$) over token, speaker, and commitment dimensions.

### Q7: Why use local Whisper rather than an external cloud transcription API?
**Response**: Enterprise technical meetings contain proprietary code, architectural roadmaps, trade secrets, and employee PII. Running local Whisper on CPU via in-process PyAV decoding guarantees 100% on-premise privacy with zero data transmission to third-party cloud speech providers.

### Q8: Is an evaluation on N=5 meetings sufficient?
**Response**: We explicitly label our quantitative evaluation as a descriptive benchmark case study. While $N=5$ (120+ structured turns) cannot establish broad population generalizability across all industries, it provides strict internal validity for our 6-stage ablation (A0 $\to$ A4b), isolating the mechanical contribution of each layer on complex negotiated meetings.

### Q9: How was ground truth created?
**Response**: Human gold-standard annotations were created under a formal 11-class protocol requiring exact transcript turn anchors, verbatim quotes, and strict missingness fallbacks (`"Not specified"` for missing owners/deadlines), with double-blind annotation and Cohen's $\kappa$ inter-annotator agreement tracking.

### Q10: How was test set leakage prevented?
**Response**: The evaluation partition (80%) was sealed and frozen via cryptographic hash locks (`POST /dataset/freeze-test`), completely preventing post-hoc heuristic calibration on test benchmarks.

### Q11: Why is A0 a fair baseline?
**Response**: A0 represents the predominant contemporary practice: feeding transcript text directly to a state-of-the-art generative LLM with a comprehensive system prompt requesting decisions, action items, and summaries.

### Q12: Why are A1–A4b fair comparisons?
**Response**: All ablation stages evaluate identical input transcripts, use the same prompt versions and greedy decoding temperature ($0.0$), and are measured against the same human ground truth.

### Q13: What are the biggest failure modes?
**Response**: As documented in our 18-class error analysis, current failure modes include: (1) highly implicit consensus without verbal confirmation, (2) acoustic turn overlap during simultaneous speech, and (3) cross-meeting decision evolution spanning multiple weeks.

### Q14: Why choose lexical token overlap over neural NLI models?
**Response**: Lexical overlap provides 100% deterministic, transparent, and ultra-low latency execution on CPU without introducing a secondary neural model that might itself hallucinate or require substantial GPU memory.

### Q15: How does this connect to Dialogue State Tracking (DST)?
**Response**: While classical DST tracks user goal slots in task oriented customer service dialogues, our FSM extends state tracking to multi-party organizational negotiations, modeling the evolutionary lifecycle of group proposals.

### Q16: What remains to be evaluated in future work?
**Response**: Large-scale benchmarking on 100+ meetings across diverse non-technical domains (medical, legal, financial) and integration with neural speaker diarization (ECAPA-TDNN).
