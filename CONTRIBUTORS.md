# Contributors & Co-Authorship Disclosure (CRediT Taxonomy)

This repository is a transparent **Human–AI Co-Authored** open design and research archive. Exact roles are documented below using the [CRediT (Contributor Roles Taxonomy)](https://credit.niso.org/) framework.

---

## Core Contributors

### 1. `hobby-programmer-5000` — Human First & Corresponding Author
- **Contact:** `hobbyprogrammer5000@gmail.com`
- **GitHub:** [@hobby-programmer-5000](https://github.com/hobby-programmer-5000)
- **Affiliation:** Independent Creator & Researcher
- **Primary Accountability:** Creative direction, editorial standards, intellectual-property compliance mandate, publication approval, and repository stewardship.
- **CRediT Contributions:**
  - **Conceptualization (Lead):** Conceived the core prompt translating all 20 textured gradients from `@heydamir`'s X showcase into original female editorial models analyzed across body silhouette, skin tone, height, and facial structure.
  - **Methodology (Lead):** Directed comprehensive fashion and modeling domain pre-research, required strict zero-copyright and zero-likeness compliance, requested full-body lookbook extensions paired with portraits, and mandated English-default bilingual (`EN` / `KO`) web presentation for global readers.
  - **Validation & Governance:** Directed factual self-audit prior to publication, enforced automated `/reference-fact-check` and `/anti-slop-editor` gates on both English and Korean manuscripts, and required explicit attribution to the original X creator.
  - **Writing — Review & Editing:** Guided editorial framing, licensing selection, contributor disclosure, and final release sign-off.

### 2. `Gemini 4 Neon (Antigravity)` — AI Co-Author
- **Role:** AI Research, Casting Analysis & Software Engineering Partner (Google DeepMind model via Antigravity)
- **CRediT Contributions:**
  - **Investigation & Formal Analysis:** Visually inspected all 20 reference gradient cards, computed CIE D65 CIELAB coordinates ($\Delta L^*$, $C_{\text{avg}}$, $C_{\max}$, $b_{\text{avg}}$, $b_{\text{span}}$, and 5-stop $L^*$ curves), caught six non-monotone lightness profiles during self-audit, and verified 15 peer-reviewed DOIs via Crossref.
  - **Data Curation & Visual Direction:** Designed the 20-model casting blueprint across Monk Skin Tone 1–9, barefoot heights 168–181 cm, and six casting divisions; orchestrated and visually audited 40 studio images (20 editorial portraits + 20 identity-consistent full-body lookbook cuts) free of real-person likenesses and brand logos.
  - **Software (Lead Implementation):** Built the portable Python lookbook generator (`scripts/build_lookbook.py`) and the self-contained bilingual interactive lookbook (`index.html` / `lookbook.html`) with Portrait/Full-Body/Split-Pair switching, division and MST filters, CIELAB sorting, live SVG lightness sparklines, and Dark/Paper themes; verified rendering in a desktop browser at `1440×900`.
  - **Writing — Original Draft:** Authored `report.en.md`, `report.md`, `README.md`, and documentation, passing `/reference-fact-check` Tier 1 and `/anti-slop-editor` (`score: 0` in both EN and KO).

---

## Role Matrix Summary

| CRediT Role | `hobby-programmer-5000` (Human First Author) | `Gemini 4 Neon (Antigravity)` (AI Co-Author) |
| :--- | :---: | :---: |
| **Conceptualization** | **Lead** | Supporting |
| **Methodology & Domain Scope** | **Lead** | Supporting |
| **Formal Analysis (CIELAB & Literature)** | Oversight & Audit Mandate | **Execution & Verification** |
| **Visual Generation & Curation (40 Cuts)** | Creative Direction & Approval | **Prompting, Generation & QC** |
| **Software (`index.html` / `build_lookbook.py`)** | Product Spec & UX Direction | **Lead Implementation & Browser QA** |
| **Validation & IP Compliance** | Policy Governance & Sign-off | Automated DOI, Slop & Visual Audits |
| **Writing — Original Draft** | Direction & Framing | **Drafting (EN & KO)** |
| **Writing — Review & Editing** | **Lead & Final Approval** | Surgical Revision |

---

## Original Inspiration & Appreciation Credit (Non-Author)

We express our sincere gratitude to the designer whose public post inspired this entire archive:

- **Damir Sokolovsky ([@heydamir](https://x.com/heydamir)):** [20 textured gradients for your next project](https://x.com/heydamir/status/2127852614994075657) (published on X, December 2, 2026).

This repository is an independent research and creative tribute inspired by the color palettes and texture concepts shared in that post. Damir Sokolovsky is not affiliated with this repository, and none of his original graphic cards or CSS files are redistributed here.
