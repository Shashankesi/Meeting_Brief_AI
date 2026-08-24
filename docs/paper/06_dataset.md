# Section 5: Dataset & Ground-Truth Protocol

## 5.1 Corpus Composition & Partitions
The evaluation dataset consists of multi-speaker technical meeting transcripts spanning sprint planning, cloud architecture reviews, and engineering retrospectives:
- **Corpus Partitions**:
  - **DEVELOPMENT Split (20%)**: 1 meeting used for prompt calibration and heuristic pattern formulation.
  - **TEST Split (80%)**: 4 held-out benchmark meetings cryptographically frozen (`POST /dataset/freeze-test`) to eliminate data leakage and post-hoc tuning.
  - **USER UPLOAD Data**: Real user recordings uploaded in `User Mode`, stored privately and completely segregated from research benchmarks.
  - **DEMO DATA**: Pre-configured sample meetings for offline demonstrations.

## 5.2 Conversational Complexity
The benchmark sessions incorporate real-world conversational dynamics:
- Multiple interacting participants (3–5 distinct speakers per session).
- Rapid turn exchanges, overlapping task proposals, mid-turn objections, revised deadlines, and unresolved debates.
- A total of 120+ structured dialogue turns.

## 5.3 Data Anonymization & Consent Governance
- All participant names in the research benchmark are pseudonymized using consistent alphanumeric identifiers (`Alice`, `Bob`, `Charlie`, `David`).
- Private organizational identifiers, API endpoints, and sensitive credentials are fully masked.
- Consent verification flags are maintained at the database level (`CONSENT_CONFIRMED`).

## 5.4 Human Ground-Truth Annotation Protocol
Reference annotations were created under a formal protocol:
1. **Taxonomic Completeness**: Annotators label every occurrence across the 11-class taxonomy.
2. **Verbatim Evidence Requirement**: Every annotated decision and action item requires bidirectional linkage to exact start/end timestamps, segment IDs, and verbatim quoted text.
3. **Strict Missingness Fallbacks**: Tasks lacking explicit owners or deadlines are marked `"Not specified"` rather than guessed.
4. **Annotator Blinding & Adjudication**: Independent double-blind annotations are measured via Cohen's $\kappa$, with disagreements adjudicated by a lead reviewer.

## 5.5 Dataset Scale Constraint
The evaluation benchmark consists of $N=5$ curated sessions. While adequate for controlled internal ablation and mechanical attribution, broader generalization across hundreds of enterprise domains requires ongoing multi-corpus expansion.
