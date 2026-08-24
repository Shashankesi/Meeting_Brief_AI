# Phase 16A — Demo & Seed Data Audit

This document traces all seed data, research benchmark data, demonstration meetings, and hardcoded values across the frontend and backend of MeetingBrief AI.

## Summary of Data Sources

| Data Entity | Source File / Endpoint | Category | Used Where | Action Taken |
|---|---|---|---|---|
| **Sprint Architecture & Database Migration Sync** | `backend/app/seeds/sample_meetings.py` (`meeting1`) | **RESEARCH BENCHMARK DATA** | Benchmark runs, Ablation experiments, Annotation Studio, Error Analysis | Tagged with `dataset_tag="Research Benchmark"`, `dataset_split="TEST"`, `ground_truth_status="VERIFIED"`. Isolated strictly to **Research Mode**. |
| **Client Feature Kickoff & Product Strategy Sync** | `backend/app/seeds/sample_meetings.py` (`meeting_demo`) | **DEMO DATA** | Interactive UI tour & feature walkthrough | Tagged with `is_demo=True`, `dataset_tag="Demo Dataset"`. Isolated strictly to **Demo Mode** with persistent `[DEMO DATA]` warning banner. |
| **User Uploads (Audio, Video, Transcripts)** | `POST /api/v1/meetings/upload` | **USER DATA** | Primary application workspace | Assigned `is_demo=False`, `dataset_tag="User Upload"`, `dataset_split=None`, `ground_truth_status="NOT_ANNOTATED"`. Visible in **User Mode**. |
| **Prompt Versions (V1, V2, V3)** | `backend/app/seeds/sample_meetings.py` | **RESEARCH BENCHMARK DATA** | Baseline and proposed experiment comparisons | Retained in Research Mode / Ablation experiments. |
| **Ground Truth Annotations** | `backend/app/seeds/sample_meetings.py` (`gt1` - `gt4`) | **RESEARCH BENCHMARK DATA** | Precision/Recall/F1 benchmark scoring | Isolated to Research Mode and Annotation Studio. |
| **Human Evaluations** | `backend/app/seeds/sample_meetings.py` (`h_eval1`, `h_eval2`) | **RESEARCH BENCHMARK DATA** | Qualitative research dashboard | Displayed in Research Mode with explicit N=1 disclaimer. |
| **Metric Percentages (100% Coverage, 0% Hallucination)** | `MeetingBriefView.tsx` | **CALCULATED / CONDITIONAL** | Brief Summary Metric Bar | Updated to dynamic states: shows computed verification values or "Available" / "Verification pending" / "Ground truth required" when unannotated. |
| **Default Selected Meeting on First Load** | `frontend/src/App.tsx` | **APPLICATION STATE** | Application root | Refactored: In User Mode, if no user meetings exist, renders Welcome Hero / Empty State. Never auto-opens demo/research meeting in User Mode. |

## Data Modes & Separation Rules

1. **USER MODE**:
   - Query: `GET /api/v1/meetings?mode=user`
   - Content: Real user-uploaded meetings only (`is_demo == False`, `dataset_tag == "User Upload"`).
   - Empty State: Displays "Welcome to MeetingBrief AI" with CTA to upload audio, video, or transcript.

2. **RESEARCH MODE**:
   - Query: `GET /api/v1/meetings?mode=research`
   - Content: Verified benchmark test/dev sets (`dataset_tag == "Research Benchmark"` or `dataset_split != null`).
   - Badges: `[RESEARCH BENCHMARK]`, `[TEST]`, `[VERIFIED GROUND TRUTH]`.
   - Disclaimers: Prominent `N = 1 — DESCRIPTIVE CASE STUDY ONLY`.

3. **DEMO MODE**:
   - Query: `GET /api/v1/meetings?mode=demo`
   - Content: Synthetic demonstration meetings (`is_demo == True` or `dataset_tag == "Demo Dataset"`).
   - Badges: `[DEMO DATA]`.
   - Banner: "You're viewing demonstration data. Upload your own meeting to generate a real brief."
