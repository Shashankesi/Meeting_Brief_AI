# Conflict Detection & Resolution Method

## 1. Conflict Taxonomy

| Conflict Type | Description | Example |
| :--- | :--- | :--- |
| `DECISION_CONFLICT` | Contradictory architectural choices or unresolved objections. | Proposal on PostgreSQL with active objections and no resolution. |
| `OWNER_CONFLICT` | Differing individuals assigned to the same deliverable without consensus. | Rahul will prepare report vs Shashank will prepare report. |
| `DEADLINE_CONFLICT` | Conflicting due dates proposed by differing stakeholders. | Friday vs Monday without agreement. |
| `COMMITMENT_CONFLICT` | Conflicting commitment capability (will do vs cannot do). | I will finish API vs I cannot finish API. |
| `EVIDENCE_CONFLICT` | Inconsistent transcript support across turns. | Contradictory factual statements. |

---

## 2. Deterministic Resolution Rules
1. **Explicit Agreement**: A conflict is marked `RESOLVED` only when subsequent turns contain explicit consensus markers (`Actually, Shashank will handle it`, `Yes, agreed`, `Approved`, `Consensus reached`).
2. **Explicit Preservation of Unresolved State**: If competing statements remain unaddressed or objections persist, the system assigns status `UNRESOLVED` and sets `resolved_value = "Unresolved"`.
3. **No Arbitrary LLM Winner Selection**: The engine prevents the LLM from silently guessing a winner.
