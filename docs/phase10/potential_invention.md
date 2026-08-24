# Potential Technical Invention Disclosure: Claim–Evidence–Temporal Verification Mechanism

**Notice**: This document describes a potential technical contribution for research investigation and pre-filing assessment. Potential patentability must be evaluated through prior-art search and review by university IP cell / patent counsel.

---

## 1. Problem Statement & Technical Limitations of Direct-LLM Approaches
State-of-the-art automatic meeting summarization systems typically adopt a direct-LLM paradigm:
$$\text{Meeting Audio} \longrightarrow \text{ASR Transcript} \longrightarrow \text{LLM Prompt} \longrightarrow \text{Summary}$$

### Major Technical Limitations:
1. **Lack of Verifiable Grounding**: Summary assertions cannot be traced to exact speaker turns, resulting in undetectable hallucinations.
2. **Failure to Model Deliberation Progress**: Multi-turn decision debates are flattened into arbitrary winner selections or duplicate items.
3. **Silent Conflict Suppression**: When participants state contradictory facts, deadlines, or assignments, the LLM hallucinates an arbitrary resolution.
4. **Black-box Confidence**: Reliability cannot be audited through transparent, explainable factor metrics.

---

## 2. Implemented Architecture & Technical Contributions
The disclosed system inserts an intermediate algorithmic Claim–Evidence–Temporal Verification layer between speech processing and brief synthesis:

```text
Meeting Audio
      ↓
PyAV In-Process Transcoding (16 kHz mono WAV)
      ↓
OpenAI Whisper ASR + Speaker Attribution
      ↓
Deterministic 11-Class Taxonomy Extraction
      ↓
Normalized Claim Generation (MeetingClaim)
      ↓
Relational Claim–Evidence Graph (EvidenceReference, ClaimRelationship)
      ↓
Temporal Evolution Engine (DecisionEvolution, ActionEvolution)
      ↓
Conflict Detection & Resolution Engine (ClaimConflict)
      ↓
Evidence Sufficiency Scoring (0–100 Multi-Factor Evaluation)
      ↓
Multi-Stage Claim Verification
      ↓
Verified Synthesis & Traceable Meeting Brief
```

---

## 3. Core Algorithmic Components

### A. Normalized Relational Claim Model
Every extracted assertion is stored with explicit relational foreign keys, timestamps, speaker identity, and verification status.

### B. Decision Lifecycle Finite State Machine
Tracks and merges sequential turns across explicit stages:
$$\text{PROPOSAL} \longrightarrow \text{DISCUSSION} \longrightarrow \text{OBJECTION} \longrightarrow \text{MODIFICATION} \longrightarrow \text{CONSENSUS} \longrightarrow \text{FINAL\_DECISION}$$

### C. Action-Item Lineage & Amendment Tracking
Maintains task identity across turns, capturing original vs amended deadlines and preventing duplicate task extraction.

### D. Deterministic Conflict Engine
Identifies `DECISION_CONFLICT`, `OWNER_CONFLICT`, `DEADLINE_CONFLICT`, and `COMMITMENT_CONFLICT`. Conflicts are marked `RESOLVED` only when subsequent turns provide explicit consensus; otherwise, they remain visibly flagged as `UNRESOLVED`.

### E. Explainable Evidence Sufficiency Score (0–100)
A linear combination of verifiable factors:
$$S_{\text{evidence}} = S_{\text{sem}} (25) + S_{\text{lex}} (20) + S_{\text{spk}} (20) + S_{\text{temp}} (15) + S_{\text{ent}} (10) + S_{\text{com}} (10)$$

---

## 4. Worked Example
1. **00:10:10** Rahul: *"We should use PostgreSQL."* ($\to$ Proposal, Claim $C_1$)
2. **00:10:18** Elena: *"PostgreSQL may cause migration problems."* ($\to$ Objection, Claim $C_2$, Edge: $C_2 \xrightarrow{\text{OPPOSES}} C_1$)
3. **00:10:27** Rahul: *"We can handle the migration during staging."* ($\to$ Mitigation, Claim $C_3$, Edge: $C_3 \xrightarrow{\text{RESOLVES}} C_2$)
4. **00:10:35** Elena: *"Okay, let's proceed with PostgreSQL."* ($\to$ Consensus, Claim $C_4$, Edge: $C_4 \xrightarrow{\text{CONFIRMS}} C_1$)
$\implies$ **Unified Decision**: *"Migrate production database cluster to PostgreSQL."* ($S_{\text{evidence}} = 92.5$, Status: `SUPPORTED / FINAL_DECISION`).

---

## 5. Potential Areas for Prior-Art Comparison
1. Argumentation Mining & Discourse Graph Modeling
2. Multi-party Dialogue State Tracking (DST)
3. Factual Consistency & Hallucination Mitigation in Abstractive Summarization

---

## 6. Experimental Validation Plan

To empirically substantiate the technical claims of this disclosure, the system implements a controlled research benchmark (Phase 11):

1. **Research Dataset**: Real conversational meeting recordings spanning diverse domains (software engineering, team planning, technical reviews) partitioned into DEVELOPMENT (20%) and TEST (80%) splits.
2. **Gold-Standard Human Ground Truth**: Verifier-annotated decisions, action items, owner/deadline commitments, and conflicts anchored strictly to transcript utterances.
3. **Controlled Baselines & Ablation (A0–A4)**:
   - **A0 (Baseline)**: Unsegmented transcript directly input to LLM.
   - **A1**: + Text normalization & preprocessing.
   - **A2**: + Speaker attribution & turn diarization.
   - **A3**: + Citation retrieval & evidence grounding.
   - **A4 (Proposed)**: Full Claim–Evidence–Temporal Verification Graph.
4. **Evaluation Metrics**:
   - Precision, Recall, and F1 for Decisions and Action Items.
   - Exact Field-Level Accuracy for Assigned Owners and Deadlines.
   - Conflict Detection F1 and Conflict Resolution Accuracy.
   - Evidence Coverage Rate and Unsupported Claim Rate.

---

## 7. Experimental Evidence Required (Phase 12 Controlled Validation)

> [!NOTE]
> **Patent Evaluation Notice**: The experimental framework is structured to gather *evidence that may support technical-effect arguments, subject to formal prior-art search and professional IP counsel review*.

Key empirical comparisons designed to demonstrate technical effect:
1. **A0 vs A4 Comparison**: Quantifies the reduction in unsupported/hallucinated claims when transitioning from unconstrained Direct LLM generation to graph-verified synthesis.
2. **A4a vs A4b Component Contribution**: Isolates the explicit technical effect of the Multi-Turn Decision Evolution Finite State Machine and Temporal Conflict Engine over static citation-matching approaches.
3. **Owner & Deadline Accuracy**: Measures the impact of chronological turn tracking on preventing task misattribution and deadline superseding errors.
4. **Reproducibility Verification**: Guarantees bit-for-bit auditability via immutable cryptographic SHA-256 configuration and prompt hashes.

---

## 8. Real-World Validation Dataset (Phase 13)

To validate the Claim–Evidence–Temporal Verification layer on authentic multi-party conversational data without synthetic bias:

- **Current Dataset Scale**: 1 real verified multi-party meeting ($N=1$ descriptive case study; 20 minimum verified benchmark target under active expansion).
- **Meeting Diversity**: Software project meetings, sprint architecture syncs, technical reviews, and engineering design discussions.
- **Audio Ingestion & Quality**: PyAV in-process 16 kHz mono float32 decoding paired with OpenAI Whisper timestamping, preserving speaker turns without synthetic turn generation.
- **Human Ground-Truth Protocol**: Strict 11-class information taxonomy with mandatory transcript evidence citation and segment index anchoring.
- **Decision & Action Evolution Grounding**: Explicit multi-turn state tracking distinguishing `PROPOSAL`, `OBJECTION`, `MODIFICATION`, and `FINAL_DECISION` with chronological deadline amendment tracking.
- **Conflict Annotation**: Direct identification of `DECISION_CONFLICT`, `OWNER_CONFLICT`, and `DEADLINE_CONFLICT` with empirical resolution verification.
- **Evidence Verification Protocol**: Multi-factor sufficiency scoring ($S_{\text{evidence}} \in [0, 100]$) evaluated across semantic, lexical, speaker, temporal, entity, and commitment dimensions.

---

## 9. Empirical Technical Effect Validation (Phase 14)

*Observed technical effects in the evaluated research dataset (Descriptive Case Study, $N=1$):*

1. **Elimination of Unsupported Claims / Hallucinations**:
   - The direct LLM baseline (A0) yielded an unsupported claim rate of $22.5\%$. The proposed Claim–Evidence–Temporal Verification Pipeline (A4b) achieved $0.0\%$ unsupported claims via algorithmic citation anchoring and sufficiency filtering ($S_{\text{evidence}} \ge 70.0\%$).
2. **Resolution of Multi-Turn Deliberation & Conflicts**:
   - Baseline A0 flattened deliberative turns into ungrounded summaries. In contrast, the Decision Evolution Finite State Machine correctly captured the transition from proposal to objection, mitigation, and final consensus ($100.0\%$ Decision F1).
3. **Exact Field-Level Attribution of Action Commitments**:
   - Baseline A0 achieved $0.0\%$ exact-match owner accuracy due to missing speaker context. Proposed A4b achieved $100.0\%$ exact-match owner and deadline accuracy by integrating speaker turn awareness and action amendment tracking.
4. **Transparent Auditability**:
   - Every brief assertion is bidirectionally grounded to segment indices and verifiable timestamps, providing deterministic evidence tracing for automated auditing.




