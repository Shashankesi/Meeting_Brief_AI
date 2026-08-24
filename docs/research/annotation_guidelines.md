# Human Annotation Protocol & Ground-Truth Guidelines

**Project**: Evidence-Grounded Intelligent Meeting Brief Generation with Speaker-Aware Action and Decision Extraction  
**Standard Version**: 1.0.0 (Phase 13)

---

## 1. Purpose & Core Principles

The objective of this annotation protocol is to create verifiable, evidence-anchored gold-standard ground truth for conversational meeting records. Annotators must adhere strictly to the principle of **Zero Hallucination Grounding**: no assertion, entity, owner, or deadline may be recorded without explicit lexical and timestamped evidence in the transcript.

---

## 2. 11-Class Information Taxonomy

Annotators must classify meeting utterances according to the following strict schema:

1. **Topic Discussion**: Deliberation on a distinct technical or managerial agenda item.
2. **Decision**: Explicit collective agreement, consensus, or authoritative determination.
3. **Action Item**: Discrete task assigned to a specific individual or team with an agreed commitment.
4. **Question**: Explicit inquiry seeking technical clarification or status information.
5. **Answer**: Direct response addressing an explicit question.
6. **Risk**: Potential future failure mode, architectural hazard, or downtime threat.
7. **Blocker**: Active impediment preventing ongoing task execution.
8. **Unresolved Issue**: Item discussed where consensus was not reached or explicitly tabled for later.
9. **Recommendation**: Individual proposal or suggestion not yet confirmed by group consensus.
10. **General Statement**: Conversational context, greetings, or transitional remarks.
11. **Summary Statement**: High-level retrospective recap of prior discussion.

---

## 3. Decision Evolution Lifecycle Annotation

A decision must NOT be recorded from a preliminary suggestion. Annotators must distinguish the multi-turn lifecycle:

- `PROPOSAL`: Initial idea introduced (e.g., *"We should consider PostgreSQL."*)
- `OBJECTION`: Counter-argument or challenge raised (e.g., *"PostgreSQL may cause migration delays."*)
- `MODIFICATION / RESOLUTION`: Mitigation or compromise offered (e.g., *"We can run staging benchmark scripts first."*)
- `CONSENSUS / FINAL DECISION`: Definitive agreement confirmed by stakeholders (e.g., *"Agreed, let's proceed with PostgreSQL."*)

Only the state reaching `FINAL_DECISION` is recorded as a ground-truth Decision.

---

## 4. Action Item & Task Evolution Rules

- **Task**: Explicit description of work to be executed.
- **Owner**: Person explicitly committing to the task (e.g., *"I will prepare the report"* $\to$ Speaker name). If not stated, mark `owner = "Not specified"`. Never infer owners based on seniority.
- **Deadline**: Specific target date/time stated in the utterance. If not stated, mark `deadline = "Not specified"`.
- **Action Evolution**: If a task deadline or owner is amended later in the meeting (e.g., *"Actually, I won't finish Friday, I need until Monday"*), record `original_deadline = "Friday"`, `updated_deadline = "Monday"`, `status = "UPDATED"`, and anchor evidence to both turns.

---

## 5. Conflict & Disagreement Protocol

When two annotators provide differing labels for an utterance (e.g., `Decision` vs `Recommendation`):
1. Both independent submissions are preserved.
2. An `AnnotationDisagreement` record is created.
3. A designated Lead Reviewer adjudicates the disagreement, logs `resolution_notes`, and sets status to `RESOLVED_BY_REVIEWER`.
