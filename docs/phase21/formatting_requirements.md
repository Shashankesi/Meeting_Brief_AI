# Primary Venue Formatting & Author Kit Requirements

**Target Venue**: ACL / EMNLP Long Paper Track  
**Official Author Kit**: Official ACL Style Files (`acl_natbib.sty`, `article.cls`)

---

## 1. Physical Layout & Geometry
- **Paper Size**: US Letter ($8.5 \times 11\text{ inches}$) or A4.
- **Columns**: Two-column format (column width: $3.0\text{ inches} / 7.7\text{ cm}$, column separation: $0.25\text{ inches} / 0.65\text{ cm}$).
- **Margins**: Top/Bottom: $1.0\text{ inch} (2.54\text{ cm})$, Left/Right: $1.0\text{ inch} (2.54\text{ cm})$.
- **Typography**: Times New Roman / Nimbus Roman (Title: 15pt bold, Section Headers: 12pt bold, Body Text: 11pt on 12pt leading, Captions/Footnotes: 9–10pt).

---

## 2. Citation & Bibliography Specifications
- **Package**: `natbib` with `acl_natbib.bst`.
- **In-Text Styles**:
  - Narrative citation: `\citet{radford2023robust}` $\to$ Radford et al. (2023)
  - Parenthetical citation: `\citep{lewis2020retrieval}` $\to$ (Lewis et al., 2020)
- **Bibliography File**: Standard BibTeX format (`references.bib`).

---

## 3. Double-Blind Anonymization Rules
- Authors must not include names, institutional affiliations, or email addresses in the submission draft.
- Self-references must be cited in the third person (*"Previous work by Smith et al. (2024)..."* rather than *"In our previous work..."*).
- Code repositories and data links must be anonymized (e.g. via Anonymous GitHub).
- File paths containing user home directories must be stripped.

---

## 4. Ethics, Limitations & Reproducibility Appendices
- **Limitations Section**: Mandatory dedicated section before references (does not count against page limits).
- **Ethics Statement**: Mandatory section addressing PII, consent, and potential misuse.
- **Reproducibility Checklist**: Required responses concerning compute, hyperparameters, and dataset splits.
