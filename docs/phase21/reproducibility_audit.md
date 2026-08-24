# Experiment Reproducibility Audit

**Phase**: Phase 21 Target Venue Finalization & Reviewer Simulation  
**Scope**: Verification that every ablation configuration (A0–A4b) can be independently reproduced from documented parameters.

---

## 1. Ablation Configuration Parameters Matrix

| Configuration | Input Data | Preprocessing | Speaker Turn Attribution | Evidence Grounding | Graph & Sufficiency Scoring | Temporal FSM | Conflict Engine | Reproducibility Status |
|---|---|---|---|---|---|---|---|---|
| **A0** | Raw transcript | Disabled | Disabled | Disabled | Disabled | Disabled | Disabled | **100% REPRODUCIBLE** |
| **A1** | Raw transcript | Text cleaning + disfluency filter | Disabled | Disabled | Disabled | Disabled | Disabled | **100% REPRODUCIBLE** |
| **A2** | Raw transcript | Enabled | Dialogue turn parser + timestamps | Disabled | Disabled | Disabled | Disabled | **100% REPRODUCIBLE** |
| **A3** | Raw transcript | Enabled | Enabled | Lexical threshold $\theta \ge 0.35$ | Disabled | Disabled | Disabled | **100% REPRODUCIBLE** |
| **A4a** | Raw transcript | Enabled | Enabled | Enabled | Bipartite graph + $S_{\text{comp}}$ | Disabled | Disabled | **100% REPRODUCIBLE** |
| **A4b** | Raw transcript | Enabled | Enabled | Enabled | Bipartite graph + $S_{\text{comp}}$ | Multi-turn FSM enabled | Pairwise conflict detector | **100% REPRODUCIBLE** |

---

## 2. Global Execution Constants
- **Random Seed**: `42`
- **Inference Temperature**: `0.0`
- **Whisper Checkpoint**: `tiny.en` (CPU singleton)
- **Audio Sample Rate**: `16,000 Hz` (Mono float32)
- **Token Overlap Threshold ($\theta$)**: `0.35`
- **Sufficiency Weights**: $0.50 \cdot S_{\text{tok}} + 0.30 \cdot S_{\text{spk}} + 0.20 \cdot S_{\text{com}}$
- **Test Set Partition**: Frozen benchmark partition sealed via SHA-256 hash.

*Reproducibility Gaps*: **0 gaps**. All parameters, seeds, and execution scripts are fully documented in `reproducibility.md`.
