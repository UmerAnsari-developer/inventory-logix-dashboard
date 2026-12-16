# InventoryLogix Project Presentation — Design Brief (Approved)

> Source: Master's approved prompt. This file records the agreed brief so every downstream
> agent works from one contract. Do not deviate without orchestrator approval.

## Objective
Deliver an MCA-evaluation-grade presentation of the **Inventory Logistics Optimization Dashboard
(InventoryLogix)** — proving what was built, how it works, and how it was tested — as
(1) an interactive HTML deck and (2) an editable `.pptx`.

## Audience
MCA university evaluators, faculty, technical reviewers. Academic + professional register.

## Deliverables
| # | File | Location |
|---|------|----------|
| 1 | `InventoryLogix_Presentation.html` | `presentation-workspace/output/` |
| 2 | `InventoryLogix_Presentation.pptx` | `presentation-workspace/output/` |
| 3 | `Presentation_Evidence_Register.md` | `presentation-workspace/output/` |
| 4 | `Presentation_QA_Report.md` | `presentation-workspace/output/` |
| 5 | `Live_Application_Screenshots/` | `presentation-workspace/output/` |
| 6 | `Presentation_README.md` | `presentation-workspace/output/` |

## Slide count
18–20 slides (target 19: the recommended 20 minus one merged section, keeping all technical evidence).

## Visual system — "Premium Corporate / Minimal White"
| Token | Value | Use |
|---|---|---|
| Background | `#FFFFFF` | slide canvas |
| Primary text | `#142B4A` | titles, headings, key figures |
| Secondary text | `#5B6573` | body, captions |
| Accent | `#21865B` | highlights, success, selected metrics, key visuals ONLY |
| Section surface | `#F4F6F8` | cards, diagram panels, table zebra |
| Border/divider | `#DCE2E8` | rules, table borders, card outlines |

Typography: Aptos / Arial / Inter (system stack). Slide titles 28–34pt, section headings 20–24pt,
body 16–20pt, captions/references 10–12pt. In HTML, use a `px` scale that maps ~1.33px per pt
at 1280×720 so the HTML and PPTX read at the same size.

Rules: generous whitespace, consistent margins, clear hierarchy per slide, no decorative
gradients/animation clutter, no generic stock imagery (real screenshots + real diagrams only),
green used sparingly.

## Hybrid layout families
1. Cover + section divider
2. Problem/solution — 2-column narrative
3. Architecture + database — diagram-led
4. Functional module — card grid
5. Application demo — screenshot-led (device frame, annotated)
6. Testing/results — table + metric cards
7. Closing

## Slide sequence (orchestrator-approved baseline)
1 Title · 2 Project Overview · 3 Problem Identification · 4 Objectives & Scope ·
5 Existing System & Limitations · 6 Proposed Solution · 7 Technology Stack ·
8 System Architecture · 9 Database Design · 10 Functional Modules Overview ·
11 Dashboard & Application Interface · 12 Inventory & Product Management ·
13 Supplier & Purchase Order Management · 14 Inventory Tracking & Movement ·
15 Application Workflow · 16 Software Testing & Validation ·
17 Results & Implementation Highlights · 18 Limitations & Future Scope ·
19 Conclusion · 20 Thank You / Questions

## Non-negotiable evidence rules
1. No invented statistics, performance numbers, or test results.
2. No feature described as implemented unless verified in source **or** the live app.
3. Implemented / Partially implemented / Future scope must be visibly distinguished.
4. Real DB tables + relationships in the ER slide.
5. Real routes/functions in architecture + workflow slides.
6. Real executed test counts in the testing slide.
7. External research only for technical explanation, never as proof of implementation.
8. Maintain `Presentation_Evidence_Register.md` with claim / source / location / verification / status / slide.
9. If evidence is missing → drop the claim or label it explicitly unverified.
10. Never expose passwords, keys, tokens, or `.env` contents.

## Technical constraints
- HTML deck: HTML5 + CSS3 + vanilla JS, 16:9, keyboard nav (←/→/Space/Home/End), slide counter,
  progress bar, fullscreen (F / F11), responsive down to 1024px and 375px.
- PPTX: PptxGenJS, `LAYOUT_16x9` (13.333in × 7.5in), editable text and native shapes/tables
  (NOT one flattened image per slide), screenshots embedded as images. Must be re-opened and
  rendered to verify validity.
- Assets live under `presentation-workspace/`, never inside `app/`.
- Original application code must not be modified for presentation convenience.

## Environment (verified at intake)
- Repo root: `D:\MCA\3rd Sem\Mini Project\Inventory Logistics Optimization Dashboard`
- Flask app RUNNING on `http://localhost:5000` (verified live via chrome-devtools) — screenshots possible
- Python 3.14.5 in `myvenv\`; Node v24.18.0 / npm 11.16.0 for PptxGenJS
- Git branch `main`, HEAD `fb921bc`

## Workspace layout
```
presentation-workspace/
├── 01-analysis/        project-analysis.md
├── 02-planning/        slide-plan.md
├── 03-design/          design-system.md + slide-specs.md
├── 04-evidence/
│   ├── screenshots/    genuine live captures
│   ├── research/       source register notes
│   └── evidence-register.md
├── 05-build/           index.html + css/ + js/ + assets/
├── 06-qa/              qa-report.md
└── output/             final deliverables
```

## Execution order (approval gates enforced)
Stage 1 intake ✔ → Stage 2 analysis (**gate**: feature matrix classified) →
Stage 3 planning (**gate**: narrative approved) → Stage 4 design ∥ evidence →
Stage 5 build (**gate**: opens) → Stage 6 QA (**gate**: PASS / PASS WITH LIMITATIONS / FAIL) →
Stage 7 corrections + re-validation.
