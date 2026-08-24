# User Mode vs Research Mode vs Demo Mode Boundary Specification

## Summary Matrix

| Capability / Attribute | USER MODE | RESEARCH MODE | DEMO MODE |
|---|---|---|---|
| **Data Scope** | User-uploaded files only | Frozen benchmark dataset & test splits | Seeded synthetic sample meetings |
| **API Filter** | `GET /meetings?mode=user` | `GET /meetings?mode=research` | `GET /meetings?mode=demo` |
| **Default View on Empty** | Welcome Hero (`[Upload Meeting]`) | Empty Benchmark notice | Empty Demo notice |
| **Badges & Labels** | `[USER UPLOAD]` | `[RESEARCH BENCHMARK]` `[TEST]` `[VERIFIED]` | `[DEMO DATA]` |
| **Demo Warning Banner** | Hidden | Hidden | Visible (`You're viewing demonstration data...`) |
| **Primary Tabs** | Brief, Transcript, Timeline, Evidence, Evolution, Conflicts, Ask Meeting | Dashboard, Dataset, Annotations, Ablations, Experiments, Human Eval | Brief, Transcript, Timeline, Evidence, Evolution, Conflicts |
| **Invention Disclosure** | Hidden (moved to Research) | Visible in Header/Dashboard | Hidden |
| **Metric Interpretation** | "Available", "Verification Pending", "Ground truth required" | Exact Precision, Recall, F1 against frozen ground truth | Demonstration metrics |
| **Privacy Redaction** | Local processing by default | Anonymization utility available | Pre-anonymized synthetic data |
| **Scientific Disclaimers** | N/A | Prominent `N=1 — DESCRIPTIVE CASE STUDY ONLY` | `DEMONSTRATION PURPOSES ONLY` |
