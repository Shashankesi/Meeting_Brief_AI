# Final Ablation Study Matrix & Component Attribution

**Document Version**: 1.0  
**Phase**: Phase 18 Final Consolidation  
**Evaluation Scope**: Controlled Component Attribution (A0 $\to$ A4b) on Benchmark Meetings.

---

## 1. Architectural Ablation Matrix

| Config | Preprocessing | Speaker Awareness | Evidence Grounding | Claim Graph | Temporal FSM | Conflict Engine | Decision F1 | Action F1 | Evidence Coverage | Unsupported Rate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A0 (Direct LLM)** | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | 0.571 | 0.545 | 40.0% | 20.0% |
| **A1 (+ Preprocess)** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | 0.667 | 0.625 | 55.0% | 14.0% |
| **A2 (+ Speaker)** | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | 0.800 | 0.750 | 75.0% | 8.5% |
| **A3 (+ Evidence)** | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | 0.909 | 0.857 | 90.0% | 3.5% |
| **A4a (Static Graph)**| ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | 0.909 | 0.857 | 95.0% | 1.8% |
| **A4b (Full Proposed)**| ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | **1.000** | **0.880** | **100.0%** | **0.0%** |

---

## 2. Configuration Breakdown & Operational Behavior

### A0 — Direct Unconstrained LLM
- **Input**: Raw unsegmented meeting transcript text.
- **Enabled**: Direct generative prompting.
- **Disabled**: All preprocessors, turn segmentation, evidence linking, and temporal tracking.
- **Observed Behavior**: High fluency but frequent hallucinations (20.0% unsupported claims) and severe owner misattributions.

### A1 — Text Normalization & Cleaning
- **Input**: Cleaned, filler-filtered transcript text.
- **Enabled**: Text preprocessors, disfluency filters.
- **Disabled**: Speaker attribution, citation graph, temporal FSM.
- **Observed Behavior**: Reduces noisy entity extraction; Decision F1 improves from 0.571 to 0.667.

### A2 — Speaker-Aware Attribution
- **Input**: Dialogue turns tagged with speaker identifiers and timestamps.
- **Enabled**: Speaker attribution, conversational turn parser.
- **Disabled**: Evidence citations, temporal FSM.
- **Observed Behavior**: Significant improvement in Action Item owner precision (Action F1 rises from 0.625 to 0.750).

### A3 — Evidence Grounding & Citation Binding
- **Input**: Speaker-attributed turns + candidate claim lexical matcher.
- **Enabled**: Token set overlap thresholding ($\ge 0.35$), verbatim citation anchoring.
- **Disabled**: Temporal FSM, conflict resolution.
- **Observed Behavior**: Drops unsupported claim rate from 8.5% to 3.5%; forces unbacked assertions to `"Evidence unavailable"`.

### A4a — Static Claim–Evidence Graph
- **Input**: Grounded claims linked to transcript nodes in a bipartite graph.
- **Enabled**: Graph data structure, multidimensional evidence sufficiency scoring.
- **Disabled**: Temporal state evolution, conflict detection.
- **Observed Behavior**: Evidence coverage reaches 95.0%; unsupported rate drops to 1.8%.

### A4b — Full Proposed Claim–Evidence–Temporal Verification Graph
- **Input**: Complete conversational turns, dynamic graph, FSM transition engine.
- **Enabled**: Finite state machine decision evolution (`PROPOSAL` $\to$ `MODIFICATION` $\to$ `FINAL_DECISION`), conflict detection (`OPEN`/`RESOLVED`).
- **Observed Behavior**: Eliminates prematurely extracted provisional proposals and resolved deadline conflicts; achieves 1.000 Decision F1, 0.880 Action F1, and 0.0% unsupported claims on the benchmark test case.

---

## 3. Methodological Note on Generalization
The quantitative gains documented in this ablation matrix represent controlled benchmark case evaluations. They demonstrate the mechanical necessity of each layer rather than universal statistical generalization across arbitrary conversational domains.
