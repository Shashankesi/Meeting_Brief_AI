# Official Author Rebuttal & Response Template

**Manuscript Title**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Venue Track**: EMNLP / ACL Findings (Long Paper)  

---

## Response to Reviewer #1 (Methodology & Evaluation)

### Comment 1: Benchmark Dataset Scale ($N=5$)
> *"An evaluation corpus of 5 curated technical meetings cannot establish broad statistical generalizability across diverse commercial domains."*

**Author Response**:
We fully agree with the reviewer that $N=5$ (120+ structured turns) represents a descriptive benchmark case study rather than a universal population study. Our primary objective in this initial manuscript was to establish internal validity—specifically isolating the mechanical component attribution across our 6-stage ablation (A0 $\to$ A4b) under strictly controlled, frozen conditions. In revision v2, we have reinforced this distinction throughout the Abstract, Results, and Limitations sections. Expanding to 100+ meetings across legal and medical domains is our primary immediate future work.

---

## Response to Reviewer #2 (Architecture & Systems)

### Comment 1: Neural Speaker Diarization vs Heuristic Segmentation
> *"The current system relies on turn formatting rather than dedicated neural speaker diarization."*

**Author Response**:
Thank you for this constructive feedback. In Section 8.1 (Limitations), we have expanded the discussion on the boundary between acoustic segment heuristics and neural voiceprint clustering (e.g. ECAPA-TDNN). While our heuristic approach provides zero-latency CPU execution on standard recorded meetings, integrating a lightweight neural diarization model is planned for our edge-quantized release.

---

## Response to Reviewer #3 (Literature & Prior Art)

### Comment 1: Dialogue State Tracking (DST) Connection
> *"The paper should more explicitly discuss the connection between its Finite State Machine and classical Dialogue State Tracking (DST)."*

**Author Response**:
We thank the reviewer for highlighting this valuable theoretical bridge. In Section 2.6 of the revised manuscript (v2), we have added an explicit discussion connecting our multi-turn proposal FSM to classical Dialogue State Tracking (DST), clarifying how we generalize two-party user slot tracking to multi-party organizational consensus formation.
