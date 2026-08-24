# Phase 21: Executive Summarization Architecture

## Overview
Meeting Brief AI generates executive summaries strictly from verified meeting facts and evidence citations, preventing LLM hallucination and eliminating UI rendering errors.

---

## 1. Grounding Pipeline

```
Transcript Turns
       ↓
11-Class Information Extraction
       ↓
Semantic Commitment Validator
  ├── Filtered Conversational Items
  ├── Needs-Review Candidates
  └── Verified Facts (Decisions, Actions, Risks, Issues)
       ↓
Evidence Grounding & Graph Integration
       ↓
Executive Summarizer (Sentence-level grounding validation)
       ↓
Structured JSON Payload + Markdown Report
```

---

## 2. Structured Summary JSON Schema

To prevent markdown parsing vulnerabilities (such as empty `#` heading cards in the frontend), the summarization engine outputs a structured schema:

```json
{
  "meeting_at_glance": {
    "purpose": "Review project progress and coordinate deliverables.",
    "duration_seconds": 1747.0,
    "duration_formatted": "29m 7s",
    "num_participants": 1,
    "verified_decisions_count": 0,
    "verified_actions_count": 0,
    "open_issues_count": 2,
    "risks_count": 1
  },
  "executive_summary_sentences": [
    {
      "text": "The team convened for a session on staff review.",
      "grounding_status": "GROUNDED"
    }
  ],
  "key_outcomes": [...],
  "decisions": [...],
  "action_items": [...],
  "risks_and_blockers": [...],
  "open_questions": [...],
  "discussion_highlights": [...],
  "follow_up_agenda": [
    {
      "item": "Review progress on assigned action items.",
      "type": "AI_RECOMMENDATION",
      "disclaimer": "AI-GENERATED RECOMMENDATION — NOT A RECORDED MEETING DECISION"
    }
  ],
  "summary_grounding_status": "GROUNDED"
}
```

---

## 3. Disclaimers & Ethical Boundary

AI-generated recommendations are explicitly marked with `AI-GENERATED RECOMMENDATION — NOT A RECORDED MEETING DECISION` and never conflated with recorded team decisions.
