# Phase 21: Summary Quality Control & Grounding Rules

## 1. Grounding Verification Pass
Before returning the executive summary, each individual sentence undergoes a verification check against extracted claims and evidence segments.

### Grounding States:
- **`GROUNDED`**: Every entity, metric, action, or decision mentioned in the sentence maps directly to a verified claim with transcript evidence quotes and timestamps.
- **`PARTIALLY_GROUNDED`**: General introductory or transition statements that summarize high-level context without asserting new unverified facts.
- **`UNSUPPORTED`**: Any sentence containing entities, deadlines, or claims absent from the transcript. **Unsupported sentences are rejected and eliminated.**

---

## 2. Decision and Action Item Verification Rules

| Condition | Action Item Classification | Decision Classification |
|---|---|---|
| First-person future with concrete task & deadline | `VERIFIED_ACTION` | N/A |
| First-person future with in-meeting narration | `REJECTED_META_COMMENTARY` | N/A |
| Social statement / greeting | `REJECTED_CONVERSATIONAL` | `REJECTED_DISCUSSION` |
| Inquiry / Question syntax | `REJECTED_QUESTION` | `REJECTED_QUESTION` |
| Hypothetical clause | `REJECTED_HYPOTHETICAL` | `REJECTED_SUGGESTION` |
| Explicit agreement / consensus signal | N/A | `VERIFIED_DECISION` |
| Individual preference / opinion (*"I think..."*) | N/A | `REJECTED_DISCUSSION` |

---

## 3. Owner & Deadline Integrity Rules
1. **Owner Rule**: If the transcript turns do not explicitly identify an assignee, the owner is strictly set to `"Not specified"`. Never guess owners based on surrounding unrelated context.
2. **Deadline Rule**: If no concrete temporal marker (*"by Friday"*, *"tomorrow"*, *"before release"*) is found in the utterance, the deadline is set to `"Not specified"`.
