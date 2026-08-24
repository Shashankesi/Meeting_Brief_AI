# Decision Evolution Mechanism

## 1. Concept & Problem Definition
In multi-speaker technical meetings, decisions rarely emerge as single, isolated statements. Instead, they progress through dynamic deliberation phases:
- An initial **Proposal** is put forward.
- Concerns or architectural **Objections** are raised.
- Mitigations or **Modifications** are formulated.
- The team reaches **Consensus** or a **Final Decision**.

Naive extraction creates multiple duplicate, conflicting, or false-positive decision entries for each turn. The Decision Evolution engine clusters deliberative turns and tracks their transition through a structured finite state machine.

---

## 2. Finite State Machine Lifecycle
```text
PROPOSAL (e.g., "We should use PostgreSQL.")
   ↓
DISCUSSION (e.g., "Let's examine write throughput.")
   ↓
OBJECTION (e.g., "PostgreSQL may cause migration problems.")
   ↓
MODIFICATION (e.g., "We can handle the migration during staging.")
   ↓
CONSENSUS / RESOLUTION (e.g., "Sounds good to everyone.")
   ↓
FINAL DECISION (e.g., "Okay, let's proceed with PostgreSQL.")
```

### State Resolution Rules
1. **Consensus Requirement**: A topic is marked `FINAL_DECISION` only if backed by explicit agreement signals (`"we decided"`, `"approved"`, `"let's proceed"`, `"we agreed on"`).
2. **Unresolved Preservation**: If an objection was raised but no subsequent consensus turn occurred, status remains `UNRESOLVED`. The system will never fabricate an artificial conclusion.
3. **Traceability**: All intermediate segment IDs and timestamps are preserved in `evidence_segment_ids` and `evolution_stages`.
