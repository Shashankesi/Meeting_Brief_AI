# Section 3: Methodology

## 3.1 Task Formulation & Representation
Let a multi-party meeting $M$ be represented as a sequence of speech turns $S = (s_1, s_2, ..., s_m)$, where each turn $s_i = (u_i, spk_i, t_{start, i}, t_{end, i})$ consists of utterance text $u_i$, speaker identity $spk_i$, and start/end timestamps.

The goal is to extract a verified executive brief $B = (D, A, R, C, \Sigma)$, comprising:
- $D = \{d_1, ..., d_k\}$: Verified decisions, where each $d_j = (text, speaker, ts, quotes, status)$.
- $A = \{a_1, ..., a_p\}$: Grounded action items, where each $a_j = (task, owner, deadline, priority, quotes)$.
- $R = \{r_1, ..., r_q\}$: Identified technical/operational risks.
- $C = \{c_1, ..., c_r\}$: Open and resolved conflicts.
- $\Sigma$: Synthesized executive summary cards.

## 3.2 11-Class Information Taxonomy
Rather than relying on unguided generative generation, we formulate an 11-class taxonomy:
1. **Decisions**: Explicit, agreed-upon commitments binding team direction.
2. **Action Items**: Concrete deliverables with assigned owners and deadlines.
3. **Topics**: Agenda discussion clusters.
4. **Questions**: Inquiries raised during discussion.
5. **Answers**: Responses resolving open questions.
6. **Risks**: Operational, architectural, or delivery vulnerabilities.
7. **Blockers**: Impediments halting task progress.
8. **Unresolved Issues**: Contested debates lacking consensus.
9. **Recommendations**: Non-binding suggestions.
10. **General Statements**: Informational status updates.
11. **Summary Statements**: Meta-recap utterances.

## 3.3 Evidence Grounding Function
For each candidate claim $c$, we compute lexical similarity across all segments $S$:
$$\text{Sim}(c, s_i) = \frac{|\text{Tokens}(c) \cap \text{Tokens}(s_i)|}{|\text{Tokens}(c)|}$$
A claim is classified as `SUPPORTED` if $\max_i \text{Sim}(c, s_i) \ge \theta$ (with $\theta = 0.35$). If no segment meets the threshold, the claim is flagged as `UNSUPPORTED` and the evidence citation is marked `"Evidence unavailable"`.
