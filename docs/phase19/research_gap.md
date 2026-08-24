# Research Gap Analysis

**Phase**: Phase 19 Verified Literature & Prior-Art Research  
**Scope**: Systematic analysis of limitations in existing literature and positioning of the proposed architecture.

---

## 1. Category 1: Generative Meeting Summarization

- **Existing Approach**: Passing raw meeting transcripts directly to large language models (e.g. GPT-4, Gemini) using abstractive summarization prompts (Hu et al., 2023; Zhong et al., 2021).
- **Observed Strengths**: High surface fluency, natural language generation, broad vocabulary.
- **Documented Limitations**: Prone to factual hallucinations (Kryscinski et al., 2020), task owner misattribution, and inability to provide verifiable proof for specific bullet points.
- **How Proposed System Differs**: Introduces an 11-class information taxonomy and lexical citation matching that anchors every decision and action item to specific transcript segments.
- **Supporting Evidence**: In our controlled ablation benchmark, evidence grounding reduced the unsupported claim rate from 20.0% (A0) to 0.0% (A4b).

---

## 2. Category 2: Action Item & Decision Extraction

- **Existing Approach**: Sequence labeling or token classification models (e.g. BiLSTM-CRF, BERT) detecting commitment utterances (Purver et al., 2007; Fernau et al., 2012).
- **Observed Strengths**: Fast single-pass inference on individual sentences.
- **Documented Limitations**: Treats utterances in isolation; cannot track whether a proposed task deadline is later revised, and fails to handle conversational objections.
- **How Proposed System Differs**: Implements a chronological Finite State Machine (FSM) that traces the multi-turn lifecycle of decisions and actions.
- **Supporting Evidence**: On benchmark meetings containing deadline revisions, baseline A0 suffered 100% temporal inversion errors, while the proposed A4b FSM correctly tracked the final agreed deadline.

---

## 3. Category 3: Retrieval-Augmented Generation (RAG) & Fact-Checking

- **Existing Approach**: Dense vector similarity search over text chunks (Lewis et al., 2020) and static NLI claim verification (Thorne et al., 2018).
- **Observed Strengths**: Effective at retrieving static knowledge passages from structured corpora.
- **Documented Limitations**: Vector chunks lack awareness of conversational speaker roles, speech turn ordering, and verbal commitment strength.
- **How Proposed System Differs**: Employs a composite sufficiency scoring formula ($S_{\text{comp}}$) that weights token set overlap, speaker identity alignment, and verbal commitment strength.
- **Supporting Evidence**: A4b achieved 100.0% evidence coverage with zero ungrounded citations on the frozen test set.

---

## 4. Category 4: Organizational Conflict Detection

- **Existing Approach**: Omission or arbitrary single-party selection during generative summarization.
- **Observed Strengths**: Produces clean, non-conflicting summary text.
- **Documented Limitations**: Masking unresolved architectural or deadline disputes deprives team leaders of crucial operational visibility.
- **How Proposed System Differs**: Explicitly detects pairwise contradictions on shared tasks and maintains transparent `OPEN` versus `RESOLVED` status objects in the brief.
- **Supporting Evidence**: In live case studies with competing ownership claims, A4b flagged the dispute under an explicit Conflicts section rather than guessing an assignee.
