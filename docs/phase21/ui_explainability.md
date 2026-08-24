# Phase 21: UI Explainability & User Experience Design

## 1. User Questions Answered in 10 Seconds
The redesigned Meeting Brief interface immediately answers four fundamental questions:
1. **What was this meeting about?** $\rightarrow$ Meeting At a Glance: Objective card + Executive Summary.
2. **What was decided?** $\rightarrow$ Verified Decisions cards with explicit consensus maker and timestamp.
3. **What do I need to do?** $\rightarrow$ Action Items table with clear task description, owner, due date, and priority.
4. **What remains unresolved?** $\rightarrow$ Risks & Blockers + Unresolved Issues & Open Questions.

---

## 2. Transparent Explainability Components

### A. Meeting At A Glance Dashboard
A clean 6-card dashboard summarizing Purpose, Duration, Verified Decisions, Action Items, Open Issues, and Operational Risks.

### B. "Needs Review" Collapsible Section
Candidate items with ambiguous commitment or exploratory phrasing (*"Maybe we should..."*) are presented transparently for human confirmation rather than displayed as verified facts.

### C. "Filtered from Final Brief" Expandable Section
Displays all phrases rejected by the Semantic Commitment Validator (*"I'll type this in here"*, *"I was going to mention..."*, *"I will be hoping to celebrate him later"*) along with explicit human-readable rationale (*"Rejected because it is social/personal conversation rather than an operational meeting commitment"*).

### D. Evidence Confidence & Coverage Clarifications
- **Evidence Coverage (100%)**: Explains that all reported meeting facts have traceable transcript citations.
- **Evidence Confidence**: Clarifies traceability strength rather than making unsubstantiated claims of semantic infallibility.

### E. Single Speaker Stream Disclaimer
Clearly communicates: *"Single speaker stream detected — Full acoustic speaker diarization is not enabled"* when processing mono audio without a multi-speaker diarization neural network.
