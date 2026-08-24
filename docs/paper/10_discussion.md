# Section 9: Discussion & Scientific Implications

## 9.1 The Insufficiency of Direct LLM Prompting
Our findings demonstrate that generating executive meeting summaries directly from raw transcripts via generative language models (A0 baseline) is fundamentally unsuited for mission-critical enterprise environments. Direct prompting prioritizes linguistic surface fluency over factual and chronological precision. Unconstrained models routinely hallucinate commitments (20.0% unsupported rate), misassign tasks to passive listeners (60.0% owner error rate), and confuse early proposals with finalized decisions.

## 9.2 The Value of Speaker-Attributed Turn Segmentation
Conversational commitments are inherently indexical—they derive meaning from *who* uttered them. Decomposing raw transcripts into speaker-attributed turns (A1 $\to$ A2) produced a +30.0% gain in Action Item Owner accuracy. Without explicit speaker attribution, models conflate someone discussing an initiative with someone taking ownership of it.

## 9.3 Why Temporal Finite State Machines Matter
Conversations are non-linear evolutionary processes. A participant proposes an idea (`PROPOSAL`), a peer objects (`OBJECTION`), a compromise is crafted (`MODIFICATION`), and the team converges (`FINAL_DECISION`). Treating a meeting as a flat bag of words causes models to capture the initial proposal rather than the final consensus. Our FSM traces this evolutionary trajectory, eliminating temporal inversion errors.

## 9.4 The Critical Need for Conflict & Disagreement Preservation
Standard summarizers tend to smooth over disagreements, arbitrarily presenting one viewpoint as consensus. In organizational governance, unresolved technical debates or competing ownership claims are essential signals for management. Explicitly modeling conflict states (`OPEN` vs `RESOLVED`) ensures transparency.

## 9.5 Privacy, Local Execution & Systems Implications
By combining in-process PyAV decoding with a thread-safe singleton cache of local OpenAI Whisper running on CPU, the entire pipeline executes on-premise. Confidential technical discussions, trade secrets, and employee PII remain on local infrastructure without incurring third-party cloud speech API dependencies or subscription costs.

## 9.6 Research vs. Engineering Scope
We emphasize the distinction between engineering validation and scientific generalizability:
- **Engineering Reliability**: Verified that arbitrary multi-format audio files (.wav, .mp3, .mp4, .mkv, .flac) decode and execute without system crashes or memory leaks across server restarts.
- **Scientific Evidence**: Verified that within our frozen benchmark test set ($N=5$), the Claim–Evidence–Temporal Verification Graph eliminates unsupported hallucinations and maximizes decision precision. Broad cross-domain generalization across hundreds of industry corpora remains an ongoing objective.
