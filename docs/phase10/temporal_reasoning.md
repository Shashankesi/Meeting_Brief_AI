# Temporal Reasoning & Evolution Engine

## 1. Decision Lifecycle State Machine
Multi-speaker technical deliberations proceed through progressive states:

```text
PROPOSAL (e.g. "We should use PostgreSQL.")
   ↓
DISCUSSION (e.g. "Let's review our transaction throughput.")
   ↓
OBJECTION (e.g. "PostgreSQL may cause migration problems.")
   ↓
MODIFICATION (e.g. "We can handle the migration during staging.")
   ↓
CONSENSUS (e.g. "Sounds good to the team.")
   ↓
FINAL DECISION (e.g. "Okay, let's proceed with PostgreSQL.")
```

Rather than treating each turn as an isolated statement, the engine collapses the entire lineage into a single logical `DecisionEvolution` entity while preserving all historical stages and segment links.

---

## 2. Action Item Evolution
Action deliverables are dynamic commitments subject to iterative amendments:
- **Owner Tracking**: Disambiguates initial proposals from final accepted assignments (`Self-assignment`, `Assigned by lead`).
- **Deadline Progression**: Compares original target commitment (e.g. `Friday`) with subsequent adjustments (`Monday is more realistic`).
- **Status State Machine**: `Assigned`, `Updated`, `Owner_Conflict`, `Deadline_Conflict`, `Unresolved`.
