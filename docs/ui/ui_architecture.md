# MeetingBrief AI — UI Architecture & Design System

## Architecture Overview

MeetingBrief AI implements a multi-mode architecture designed to isolate real user data, synthetic demonstration syncs, and scientific research benchmark evaluation runs.

```
                  ┌─────────────────────────────────────┐
                  │          MeetingBrief AI            │
                  └──────────────────┬──────────────────┘
                                     │
         ┌───────────────────────────┼───────────────────────────┐
         ▼                           ▼                           ▼
  ┌──────────────┐            ┌──────────────┐            ┌──────────────┐
  │  USER MODE   │            │ RESEARCH MODE│            │  DEMO MODE   │
  └──────┬───────┘            └──────┬───────┘            └──────┬───────┘
         │                           │                           │
  • Real Uploads only         • Benchmark Test/Dev Sets   • Synthetic Samples
  • Empty Welcome Hero        • Annotation Studio         • [DEMO DATA] Badge
  • Executive Brief           • Ablation Experiments (A0) • Demo Warning Banner
  • Diarized Transcript       • Research Dashboard (N=1)  • Guided Walkthrough
  • Claim Evidence Graph      • Patent/Invention Modal
  • Temporal Evolution
  • Conflict Dashboard
```

## State Management & Isolation

1. **Mode Switcher**:
   - Stored in React state `userMode: 'user' | 'research' | 'demo'`.
   - On mode switch, the client invokes `api.listMeetings(userMode)`.
   - The meeting selector is strictly filtered to only show meetings matching the active mode.

2. **Default First-Load Experience**:
   - In **User Mode**, if `meetings.length === 0`, the application displays the **Welcome to MeetingBrief AI** hero card with an `[Upload Meeting]` CTA. No mock/demo meeting is automatically populated or selected.

3. **Labeling & Provenance**:
   - Every meeting renders a `DataSourceIndicator` component directly above/beside the meeting title.
   - Indicators:
     - `[USER UPLOAD]` (Blue)
     - `[DEMO DATA]` (Purple)
     - `[RESEARCH BENCHMARK] [TEST] [VERIFIED]` (Emerald/Teal)

4. **Visual Design System**:
   - Deep Navy Slate Theme (`slate-950` base, `slate-900` card panels, `slate-800` borders).
   - Color Semantic Hierarchy:
     - **Emerald / Teal**: Verified statements, grounded claims, consensus decisions.
     - **Blue**: Information chips, speakers, neutral timestamps.
     - **Amber / Yellow**: Unresolved discussions, pending verifications, AI recommendations.
     - **Rose / Red**: Conflicts, blockers, high-impact risks, error diagnostics.
   - Micro-interactions: Segment jump-to-highlighting, evidence cross-linking, responsive badge chips.
