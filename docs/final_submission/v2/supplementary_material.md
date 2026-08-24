# Supplementary Material: Meeting Brief AI (Submission v2)

---

## 1. 11-Class Taxonomy Full Operational Definitions
1. **Decisions**: Explicit, agreed-upon commitments binding team direction (*"We decided to deploy on Monday"*).
2. **Action Items**: Deliverables assigned to a specific owner with an explicit deadline (*"Alice will update terraform modules by Wednesday"*).
3. **Topics**: Discussion subjects and agenda items (*"Database Migration Strategy"*).
4. **Questions**: Inquiries and investigative queries (*"What is the estimated downtime?"*).
5. **Answers**: Responses providing factual resolution to questions (*"Downtime is under five minutes"*).
6. **Risks**: Architectural, operational, or business vulnerabilities (*"Weekend deployment increases outage risk"*).
7. **Blockers**: Dependencies impeding forward progress (*"Awaiting security review approval"*).
8. **Unresolved Issues**: Contested debates lacking team consensus (*"Open dispute on monolith vs microservices"*).
9. **Recommendations**: Non-binding suggestions and thoughts (*"We might consider looking into Redis later"*).
10. **General Statements**: Informational status updates (*"Staging environment is currently online"*).
11. **Summary Statements**: Meta-recap utterances (*"To summarize today's discussion: ... "*).

---

## 2. Evaluation Formulas & Definitions

$$\text{Decision Precision} = \frac{|D_{\text{pred}} \cap D_{\text{gt}}|}{|D_{\text{pred}}|}, \quad \text{Decision Recall} = \frac{|D_{\text{pred}} \cap D_{\text{gt}}|}{|D_{\text{gt}}|}$$

$$\text{Decision F1} = \frac{2 \cdot \text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

$$\text{Evidence Coverage Rate} = \frac{|\{c \in C_{\text{pred}} \mid \text{status}(c) = \text{SUPPORTED}\}|}{|C_{\text{pred}}|} \times 100\%$$

$$\text{Unsupported Claim Rate} = \frac{|\{c \in C_{\text{pred}} \mid \text{status}(c) = \text{UNSUPPORTED}\}|}{|C_{\text{pred}}|} \times 100\%$$

---

## 3. Human Likert Evaluation Guidelines
Evaluators rate generated briefs across seven criteria on a 1–5 integer scale:
- **1 (Unacceptable)**: Severe hallucinations, unusable output.
- **3 (Acceptable)**: Usable but contains omissions or minor misattributions.
- **5 (Excellent)**: Completely grounded, perfectly attributed, and concisely structured.
