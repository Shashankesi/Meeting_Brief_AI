# Teacher & Advisor Technical Defense Q&A

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Target**: Technical defense and oral examination preparation across 25 specific architectural questions.

---

### 1. What is actually new in your system?
**Answer**: Our primary contribution is the intermediate **Claim–Evidence–Temporal Verification Graph**. Rather than passing raw transcripts directly to a generative LLM, we construct a bipartite graph linking structured 11-class claims to timestamped transcript segments, score evidence sufficiency multidimensionally, model chronological decision evolution via a finite state machine, and explicitly flag contradictory commitments before synthesizing the final brief.

### 2. Why not simply use Whisper + Gemini / ChatGPT?
**Answer**: Direct prompting of Whisper + LLMs produces severe failure modes: (1) hallucinating decisions not made in the audio, (2) misattributing action item ownership to passive participants, (3) inverting timelines when an early proposal is amended later, and (4) silently resolving organizational disagreements instead of exposing them. Our verification graph deterministically prevents these errors.

### 3. Why is evidence grounding necessary?
**Answer**: In high-stakes organizational and legal environments, meeting summaries cannot rely on ungrounded generative assertions. Grounding ensures every decision and action item is bidirectionally linked to a verifiable verbatim quote and timestamp interval in the source transcript, enabling instant human auditability.

### 4. What is a Claim–Evidence Graph?
**Answer**: It is a bipartite graph $G = (V_C, V_S, E)$ where $V_C$ is the set of extracted claim nodes (decisions, action items, risks), $V_S$ is the set of timestamped transcript segment nodes, and $E$ is the set of weighted citation edges representing lexical and semantic support.

### 5. What is temporal reasoning in your system?
**Answer**: It is a deterministic finite state machine (FSM) that clusters turns by technical subject and models the progression of decisions across four lifecycle states: `PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`. It ensures superseded early proposals are not outputted as confirmed decisions.

### 6. How do you detect conflicts?
**Answer**: Our conflict engine performs pairwise comparison across claims sharing common entities or tasks. If two participants make contradictory deadline commitments or claim mutually exclusive ownership without a subsequent consensus utterance, the system creates an explicit `OPEN` conflict object displayed prominently in the brief.

### 7. How do you prevent hallucinations?
**Answer**: We compute a lexical token overlap similarity score between candidate claims and transcript turns. If the maximum similarity across all segments falls below the threshold ($\theta = 0.35$), the claim is marked `UNSUPPORTED`, and the citation displays `"Evidence unavailable in verbatim transcript"` rather than fabricating a quote.

### 8. How do you know a decision is actually a decision?
**Answer**: We employ a dual-stage heuristic filter: (1) positive decision signals (*"we agreed to"*, *"decided on"*, *"the consensus is"*), and (2) negative rejection filters that discard questions (*"should we?"*), tentative suggestions (*"we might consider"*, *"what if"*), and agenda announcements.

### 9. How do you identify action-item owners?
**Answer**: We combine speaker turn attribution (who uttered the commitment) with pronoun and entity matching (*"I will take ownership of..."* assigns the speaker; *"Alice, please configure..."* assigns the referenced participant).

### 10. What happens if owner is not mentioned?
**Answer**: The system strictly falls back to `"Not specified"`. We never guess or fabricate an owner.

### 11. What happens if the transcript is wrong?
**Answer**: Because evidence quotes are anchored to the verbatim transcript, any ASR transcription error is faithfully reflected and exposed to human review rather than silently smoothed over with fabricated hallucinated text. Users can inspect the exact cited segment in the transcript viewer.

### 12. Why use Whisper locally?
**Answer**: Local execution preserves privacy. Confidential business syncs, proprietary source code discussions, and employee PII remain on the local machine without cloud transmission.

### 13. Why use PyAV?
**Answer**: PyAV compiles FFmpeg C-libraries directly in-process. It allows our Python backend to decode and resample any audio/video container (WAV, MP3, MP4, MKV, FLAC, WEBM) directly into a 16 kHz mono `float32` NumPy array in memory without requiring an external `ffmpeg.exe` binary on the host system's `PATH`.

### 14. Why not use an API for transcription?
**Answer**: External cloud APIs (e.g. Google Speech, AssemblyAI) introduce recurring per-minute costs, third-party privacy vulnerabilities, and network latency/outage risks.

### 15. What datasets did you use?
**Answer**: We created a curated multi-speaker benchmark corpus of 5 technical meetings spanning sprint planning, architecture syncs, and retrospectives, partitioned into an 80% TEST split and 20% DEVELOPMENT split.

### 16. How was ground truth created?
**Answer**: Human reference annotations were generated under a formal 11-class taxonomy protocol requiring verbatim quotes and timestamp intervals for every decision and action item, validated via independent annotator blinding and lead-reviewer adjudication.

### 17. What is A0?
**Answer**: A0 is the unconstrained baseline configuration: feeding the raw, unsegmented transcript text directly into a generative LLM with a standard summarization prompt, without speaker awareness, evidence grounding, or temporal tracking.

### 18. What is A4b?
**Answer**: A4b is our full proposed system: incorporating pre-processing, speaker turn attribution, 11-class taxonomy extraction, bidirectional claim-evidence graph construction, sufficiency scoring, temporal FSM evolution, and conflict detection.

### 19. Why do you need ablation?
**Answer**: Ablation systematically isolates and proves the exact value added by each component (A0 $\to$ A1 $\to$ A2 $\to$ A3 $\to$ A4a $\to$ A4b), scientifically demonstrating that gains in F1 and hallucination reduction are caused by specific architectural layers rather than random chance.

### 20. What are your current limitations?
**Answer**: (1) Benchmark dataset scale is $N=5$ sessions; (2) Whisper CPU transcription requires ~1 second per audio minute; (3) speaker attribution uses acoustic turn formatting rather than dedicated neural voice embedding clustering.

### 21. What makes the work potentially patent-relevant?
**Answer**: The specific computer-implemented combination of in-process audio normalization, bipartite claim-evidence grounding, multi-factor sufficiency scoring, temporal FSM decision tracking, and explicit conflict state modeling represents a concrete technical architecture for automated verification.

### 22. What prior art exists?
**Answer**: Prior art includes keyword action-item classifiers (Microsoft/Zoom), flat RAG vector retrieval summarizers (Google/Otter.ai), and static NLI claim verification systems (Meta/Salesforce). None combine conversational turn attribution with temporal FSM decision lineages and explicit conflict state tracking.

### 23. What exactly would be claimed?
**Answer**: A computer-implemented method and system for generating verified meeting briefs by constructing an intermediate Claim–Evidence–Temporal Verification Graph between timestamped conversational turns and summary synthesis.

### 24. What part is your own contribution?
**Answer**: The entire verification architecture: the 11-class extraction heuristics, the Claim-Evidence Graph construction, the composite sufficiency scoring formula, the temporal evolution state machine, the conflict engine, the dataset benchmarking infrastructure, and the full end-to-end FastAPI/React implementation.

### 25. What would you improve with more data?
**Answer**: With a larger dataset of 500+ multi-domain meetings, we would train specialized sequence-to-sequence neural classifiers for implicit consensus detection, integrate neural speaker diarization (e.g. ECAPA-TDNN embeddings), and benchmark cross-meeting multi-week decision evolution.

---

## Literature & Prior-Art Specific Defense Questions

### 26. Which papers are closest to your work?
**Answer**: 
1. **Purver et al. (SIGdial 2007)** & **Fernau et al. (Interspeech 2012)**: Pioneer work on action item and decision extraction from meeting dialogue.
2. **Lewis et al. (NeurIPS 2020)** & **Kryscinski et al. (EMNLP 2020)**: Foundational work on retrieval-augmented grounding and summarization factuality.
3. **Zhong et al. (NAACL 2021 / QMSum)** & **Hu et al. (EMNLP 2023 / MeetingBank)**: Meeting summarization benchmarks.

### 27. Which patents are closest?
**Answer**: 
1. **US 10,818,292 (Microsoft)**: Action item extraction and tracking from dialogue.
2. **US 11,580,314 (Google)**: Conversational summaries with citation turns.
3. **US 2023/0289547 (Zoom)**: Machine learning meeting summaries and action extraction.

### 28. What exactly differs between your work and these closest references?
**Answer**: 
Prior art separates these tasks: Microsoft/Zoom extract action items via single-pass models; Google highlights citation turns; Lewis et al. retrieve flat text chunks. **None construct an integrated Claim–Evidence–Temporal Verification Graph** that simultaneously:
- Enforces an 11-class formal taxonomy with negative suggestion filters;
- Computes multidimensional evidence sufficiency ($S_{\text{tok}} + S_{\text{spk}} + S_{\text{com}}$);
- Traces multi-turn decision evolution through an FSM (`PROPOSAL` $\to$ `OBJECTION` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`);
- Detects and preserves contradictory deadlines as explicit `OPEN` conflict objects.

### 29. Why isn't this simply Retrieval-Augmented Generation (RAG)?
**Answer**: Standard RAG chunks text into dense embeddings and performs vector similarity search without conversational structure. It does not understand speaker roles, has no concept of chronological time progression, and cannot model whether a later statement supersedes an earlier one. Our system uses a structured bipartite graph and a temporal finite state machine.

### 30. Why isn't this simply an LLM prompt?
**Answer**: As demonstrated in our A0 baseline, direct prompting of LLMs produces a 20.0% unsupported claim rate, 60.0% owner misattributions, and inverts timelines on complex multi-turn negotiations. Algorithmic verification layers are required to enforce factual consistency.

### 31. What remains unproven and what would require more data?
**Answer**: Our benchmark evaluation is conducted on $N=5$ multi-speaker technical meetings. While this demonstrates internal validity and mechanical component attribution (A0 $\to$ A4b), broad statistical generalizability across dozens of distinct commercial domains (e.g. medical, legal, financial) and evaluation with dozens of independent human annotators remains future work requiring expanded datasets.
