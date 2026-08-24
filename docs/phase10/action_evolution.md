# Action-Item Evolution & Task Lineage

## 1. Dynamic Task Commitments
Action items in meetings are frequently amended across turns:
- Target deadlines are shifted (`"I'll finish by Friday"` $\to$ `"Actually, Monday is more realistic"`).
- Owners are clarified or reassigned (`"Rahul will prepare it"` $\to$ `"Actually, Shashank will handle it"`).

Rather than generating multiple decoupled or contradictory action items, the Action Evolution Engine links these turns to a single logical deliverable.

---

## 2. Representation & Data Fields
Each `ActionEvolution` entity maintains:
- `task_identity`: Canonical task title (e.g. `Prepare API specifications & documentation`).
- `owner`: Verified owner or `"Not specified"` if unsupported.
- `original_deadline`: Initial commitment timestamp/day (e.g. `Friday`).
- `current_deadline`: Updated and active deadline (e.g. `Monday`).
- `status`: `Assigned`, `Updated`, `Deadline_Conflict`, or `Owner_Conflict`.
- `deadline_history`: List of chronological timestamps, speakers, and reasons for amendment.
- `owner_history`: List of self-assignments and delegations.
- `evidence_segment_ids`: Transcript segment IDs grounding the commitment evolution.

---

## 3. Disambiguation Rules
- **Self-Assignments**: Detected via direct first-person commitments (`"I will"`, `"I can"`, `"I'll handle"`).
- **Delegations**: Detected via explicit assignments (`"<Speaker> will prepare"`).
- **Amendments vs Conflicts**: If the same speaker updates their own commitment or consensus is established, status is `Updated`. If opposing deadlines or owners are declared by distinct speakers without consensus, status is flagged as a conflict.
