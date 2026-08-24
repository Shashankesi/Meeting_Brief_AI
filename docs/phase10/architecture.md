# Phase 10: Claim–Evidence–Temporal Verification Architecture

## 1. System Overview
The **Claim–Evidence–Temporal Verification Engine** introduces a deterministic, speaker-aware, evidence-grounded framework for tracking and verifying meeting claims as dynamic conversational entities that evolve over time.

```text
Meeting Audio
      ↓
PyAV In-Process Transcoding (16 kHz mono WAV)
      ↓
Whisper / Speech Recognition + Diarization
      ↓
Non-Destructive Preprocessing & Segmentation
      ↓
11-Class Taxonomy Information Extraction
      ↓
Claim Extraction & Normalization
      ↓
Claim–Evidence Relational Graph
      ↓
Temporal Relationship Analysis
      ↓
Decision Lifecycle Evolution (Proposal → Objection → Modification → Consensus → Final Decision)
      ↓
Action Item Evolution (Initial Target → Amendment History → Current Deadline)
      ↓
Deterministic Conflict Detection & Resolution
      ↓
Evidence Sufficiency Scoring (0–100 Multi-Factor Verification)
      ↓
Multi-Stage Claim Verification
      ↓
Verified Evidence-Grounded Meeting Brief Synthesis
```

---

## 2. Key Modules & Responsibilities

| Module | File | Core Functionality |
| :--- | :--- | :--- |
| **Temporal Engine** | `temporal_engine.py` | Normalized claim extraction, graph generation, candidate pair indexing, Evidence Sufficiency Score (0–100). |
| **Evolution Engine** | `evolution_engine.py` | Decision lifecycle tracking (Proposal → Objection → Modification → Consensus → Final Decision) and Action item amendment history. |
| **Conflict Engine** | `conflict_engine.py` | Decision, Owner, Deadline, and Commitment conflict detection and deterministic resolution. |
| **Claim Verifier** | `claim_verifier.py` | Multi-stage claim validation (`SUPPORTED`, `PARTIALLY_SUPPORTED`, `UNSUPPORTED`, `CONFLICTED`, `UNRESOLVED`). |
| **API Endpoints** | `routers/temporal.py` | REST endpoints for claims, evidence graph, relationships, conflicts, decision evolution, action history, and invention doc. |
| **Frontend UI** | `components/` | `EvidenceExplorer`, `EvolutionTimeline`, `ConflictDashboard`, `PatentDocModal`. |

---

## 3. Computational Complexity Analysis
- **Transcript Segmentation**: $O(N)$ where $N$ is total word/token count.
- **Candidate Segment Indexing**: $O(K \log N)$ where $K$ is the number of extracted claims. Token-indexed candidate matching restricts similarity checks to active topic clusters rather than performing all-to-all $O(N^2)$ comparisons.
- **Temporal Progression Ordering**: $O(K \log K)$ sorting by start timestamp.
- **Graph Traversal & Resolution**: $O(V + E)$ where $V$ is number of claims + evidence segments and $E$ is number of relationships.
