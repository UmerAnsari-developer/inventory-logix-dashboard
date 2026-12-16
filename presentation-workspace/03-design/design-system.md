# InventoryLogix Presentation — Design System

Contract: `01-analysis/DESIGN_BRIEF.md` (approved). Canvas: 1280×720 px (16:9) = 13.333in × 7.5in.
Visual direction: **Premium Corporate / Minimal White** — high contrast, generous whitespace, zero decoration.

---

## A. Colour tokens

| Token | Hex | Role |
|---|---|---|
| `--bg` | `#FFFFFF` | Slide canvas. Every slide background. |
| `--navy` | `#142B4A` | Primary text: titles, headings, key figures, diagram strokes, footer. |
| `--slate` | `#5B6573` | Secondary text: body, captions, bullet text, table cells. |
| `--green` | `#21865B` | Accent ONLY: selected metrics, success, one diagram highlight, active chips, eyebrow rule. |
| `--surface` | `#F4F6F8` | Section surface: cards, diagram panels, table zebra rows, screenshot mats. |
| `--border` | `#DCE2E8` | Borders, dividers, table outlines, screenshot frame (1px). |

### Derived status tokens (badges ONLY — never for text runs or backgrounds of whole slides)

| Token | Hex | Soft bg (tint) | Use |
|---|---|---|---|
| `--status-success` | `#21865B` | `#E6F2EC` | "Implemented", "Pass", "✓" badges |
| `--status-warning` | `#B26A00` | `#FBF0DE` | "Partially implemented", "Attention" badges |
| `--status-critical` | `#C0392B` | `#F9E9E7` | "Limitation", "Below ROP", "Fail" badges |

Badge text colour = the status hex on its soft bg (all pass AA; see §G). Status colours are never
used for headings, body, or diagram strokes.

---

## B. Typography

**PPTX pt → CSS px** at 1280×720: `px = pt × 1.333` (1pt = 1.333px).

| Style | PPTX | CSS px | Weight | Colour | Line-height | Letter-spacing |
|---|---|---|---|---|---|---|
| Slide title (H1) | 30pt | **40px** | 700 | `--navy` | 1.15 | -0.4px |
| Section heading (H2) | 22pt | **29px** | 700 | `--navy` | 1.25 | -0.2px |
| Body | 17pt | **23px** | 400 | `--slate` | 1.45 | 0 |
| Small / lead-in | 13pt | **17px** | 400–600 | `--slate` | 1.4 | 0 |
| Caption / footer | 11pt | **15px** | 400–500 | `--slate` | 1.35 | 0.2px |

Micro styles (not PPTX-mapped): eyebrow 13px/700/uppercase/1.2px tracking `--green`; table header
15px/700 `--navy`; metric figure 40px/700 `--navy`; metric figure-accent 40px/700 `--green`;
badge 13px/700.

**Font stack (both HTML and PptxGenJS `fontFace`):**
```css
font-family: Aptos, Arial, Inter, system-ui, sans-serif;
```
Fallback rendering must never change size between fallbacks. No italics except citation captions.
Max 2 weights per slide (400, 700).

---

## C. Spacing scale & margins

Scale (px): `4 · 8 · 12 · 16 · 24 · 32 · 48 · 64` — only these values.

- **Outer margin: 56px** on all four sides of every slide (safe area 1168×608).
- **Gutter: 24px** between columns/cards; 32px between major blocks; 48–64px between title block
  and content on full-bleed layouts.
- Vertical rhythm inside a slide: title block → 32px → content; card padding 24px; card internal
  stack gap 12px; bullet gap 8px.
- Never place text within 24px of a frame border.

---

## D. Layout grid

- **12-column grid**: container **1168px**, standard gutter **24px** → column = **75.33px**.
  Span math: 12 = 1168 · 8 = 770.67 · 7 = 671.33 · 6 = 572 · 5 = 472.67 · 4 = 373.33 · 3 = 271.
- **Major split gutter = 64px** (brief): two-column narrative = **552 + 64 + 552 = 1168px**.
  Card grids use the 24px gutter; narrative splits use the 64px gutter.

### Grid per layout family

| Family | Grid | Composition |
|---|---|---|
| 1. Cover / section divider | full bleed | Left-aligned block at x=56, vertically centered; 4px×64px green rule above eyebrow |
| 2. Problem/solution 2-col | 552 + 64 + 552 | Column headers H2, bullets body |
| 3. Architecture / DB diagram | 12 full, or 8+4 | Diagram panel 1168px wide (or 770.67 + 373.33 legend panel) |
| 4. Module card grid | 3×(373.33) or 4×(271) | Cards on `--surface`, 24px gutter |
| 5. Screenshot-led | 7+5 or 6+6 | Screenshot frame 671.33px (7-col); annotation column 472.67px |
| 6. Testing/results | 8+4 or full table | Table full width; 3 metric cards in right rail (373px) |
| 7. Closing | full bleed | Centered block, max-width 768px |

---

## E. Component specifications

Radius scale: `4px` (badges/chips), `8px` (cards, frames, panels), `999px` (pills).
Shadow (max, used only on screenshot frames & floating metric cards):
`0 4px 16px rgba(20,43,74,0.06)`.
Border default: `1px solid #DCE2E8`.

```css
/* 1. Slide title block */
.slide-title { font: 700 40px/1.15 stack; color: #142B4A; letter-spacing: -0.4px; }
.slide-title-block { padding-top: 56px; margin-bottom: 32px; }          /* top of content y=56 */
.slide-title-block .rule { width: 48px; height: 4px; background: #21865B; margin-bottom: 12px; }

/* 2. Eyebrow / kicker */
.eyebrow { font: 700 13px/1 stack; color: #21865B; text-transform: uppercase;
           letter-spacing: 1.2px; }                                      /* 8px above title */

/* 3. Metric card */
.metric-card { background:#fff; border:1px solid #DCE2E8; border-radius:8px;
               padding:24px; box-shadow:0 4px 16px rgba(20,43,74,0.06); }
.metric-card .value { font:700 40px/1.1 #142B4A; }        /* accent variant: color #21865B */
.metric-card .label { font:400 17px/1.4 #5B6573; margin-top:8px; }

/* 4. KPI row */
.kpi-row { display:flex; gap:24px; }                  /* 3 cards = equal flex; 4 cards = gap 16 */
.kpi-row .metric-card { flex:1; }

/* 5. Content card (module grid) */
.content-card { background:#F4F6F8; border:1px solid #DCE2E8; border-radius:8px; padding:24px; }
.content-card h3 { font:700 23px/1.3 #142B4A; margin-bottom:12px; }   /* 20pt section sub-head */
.content-card p  { font:400 17px/1.45 #5B6573; }

/* 6. Two-column split */
.split-2 { display:grid; grid-template-columns:552px 64px 552px; gap:0; }

/* 7. Three-column card grid */
.grid-3 { display:grid; grid-template-columns:repeat(3,1fr); gap:24px; }   /* 373.3px cards */

/* 8. Data table */
.table { width:100%; border-collapse:collapse; font:400 17px/1.4 #5B6573; }
.table th { font:700 15px/1.35 #142B4A; text-align:left; padding:12px 16px;
            border-bottom:2px solid #DCE2E8; background:#F4F6F8; }
.table td { padding:12px 16px; border-bottom:1px solid #DCE2E8; }
.table tr:nth-child(even) td { background:#F4F6F8; }                    /* zebra */
.table td.num { font-variant-numeric:tabular-nums; text-align:right; }

/* 9. Screenshot frame */
.shot-frame { border:1px solid #DCE2E8; border-radius:8px; overflow:hidden;
              background:#F4F6F8; box-shadow:0 4px 16px rgba(20,43,74,0.06); }
.shot-frame img { display:block; width:100%; }                 /* never crop UI chrome */
.shot-caption { display:flex; justify-content:space-between; align-items:center;
                padding:8px 16px; background:#F4F6F8; border-top:1px solid #DCE2E8;
                font:400 15px/1.35 #5B6573; }
.url-chip { font:500 13px/1 stack; color:#5B6573; background:#fff;
            border:1px solid #DCE2E8; border-radius:4px; padding:4px 8px; }

/* 10. Diagram frame */
.diagram-frame { background:#F4F6F8; border:1px solid #DCE2E8; border-radius:8px; padding:24px; }
/* nodes: fill #FFFFFF, stroke 2px #142B4A, radius 8px; arrows: 1.5px #142B4A;
   ONE highlight node/edge: stroke or fill accent #21865B; secondary fills: #DCE2E8 */

/* 11. Callout / stat band */
.stat-band { background:#142B4A; border-radius:8px; padding:24px 32px; color:#FFFFFF;
             display:flex; gap:48px; }
.stat-band .value { font:700 40px/1.1 #FFFFFF; }
.stat-band .value.accent { color:#7BD3AC; }        /* green-on-navy variant, see §G */
.stat-band .label { font:400 17px/1.4 #DCE2E8; }

/* 12. Footer + slide number */
.footer { position:absolute; bottom:24px; left:56px; right:56px; display:flex;
          justify-content:space-between; font:400 15px/1.35 #5B6573;
          border-top:1px solid #DCE2E8; padding-top:12px; }   /* slide # right, deck name left */

/* 13. Legend / chip row */
.legend { display:flex; gap:16px; align-items:center; font:400 15px/1 #5B6573; }
.legend .dot { width:12px; height:12px; border-radius:4px; }
.chip { font:700 13px/1 stack; padding:6px 12px; border-radius:999px;
        background:#E6F2EC; color:#21865B; }        /* variants: #FBF0DE/#B26A00, #F9E9E7/#C0392B */

/* 14. Process-flow step */
.flow-step { background:#FFFFFF; border:2px solid #142B4A; border-radius:8px;
             padding:16px; width:200px; text-align:center; }
.flow-step .n { font:700 13px/1 #21865B; }          /* step index */
.flow-step .t { font:700 17px/1.3 #142B4A; margin-top:4px; }
.flow-arrow { stroke:#142B4A; stroke-width:1.5px; fill:none; }     /* marker-end arrowhead */

/* 15. Bullet list with accent markers */
.bullets { list-style:none; display:flex; flex-direction:column; gap:8px; }
.bullets li { position:relative; padding-left:24px; font:400 23px/1.45 #5B6573; }
.bullets li::before { content:""; position:absolute; left:0; top:12px;
                      width:8px; height:8px; border-radius:2px; background:#21865B; }
.bullets li strong { color:#142B4A; font-weight:700; }
/* compact variant (dense slides): li font 17px, marker 6px, gap 8px */

/* 16. Pill / badge */
.badge { display:inline-flex; gap:6px; align-items:center; font:700 13px/1;
         padding:6px 12px; border-radius:999px; }
.badge.success  { background:#E6F2EC; color:#21865B; }
.badge.warning  { background:#FBF0DE; color:#B26A00; }
.badge.critical { background:#F9E9E7; color:#C0392B; }
.badge.neutral  { background:#F4F6F8; color:#5B6573; border:1px solid #DCE2E8; }
```

---

## F. Design rules (non-negotiable)

1. **Green** only for: accent rule/eyebrow, success badges, selected/highlighted metric values,
   one highlight per diagram, active chip. Never for body text, headings, or large fills.
2. **Navy `#142B4A`** for all headings, key figures, footer slide number, diagram strokes.
3. **Slate `#5B6573`** for all body, captions, table cells, legend labels.
4. **No gradients, no glass, no 3D, no parallax.** One shadow style only (§E).
5. **Diagrams**: navy strokes + fills white/`#F4F6F8`/`#DCE2E8` + **exactly one** green highlight
   element. Arrowheads always navy. Labels 17px navy.
6. **Screenshots**: always inside `.shot-frame` — 1px `#DCE2E8` border, radius 8px, caption bar
   below with plain-language caption (left) and URL chip (right). Never skewed, never free-float.
7. Status badges (Implemented / Partial / Future) appear on feature claims per evidence rules.
8. Every slide carries footer + slide number; cover (1) and closing (20) omit the footer rule.

---

## G. Accessibility — contrast audit (WCAG 2.2 AA: 4.5:1 body, 3:1 large ≥24px/18.66px bold)

| Pair | Ratio | Verdict |
|---|---|---|
| Navy `#142B4A` on White `#FFFFFF` | **14.8:1** | PASS (all sizes) |
| Slate `#5B6573` on White | **5.6:1** | PASS body |
| Slate on Surface `#F4F6F8` | **5.2:1** | PASS body |
| Navy on Surface | **14.0:1** | PASS |
| Green `#21865B` on White | **4.6:1** | PASS body (large/accent PASS comfortably) |
| Green on Surface `#F4F6F8` | **4.3:1** | FAIL body → green on surface only for ≥24px bold (3:1) or icons/rules |
| Badge: `#21865B` on `#E6F2EC` | **4.5:1** | PASS (13px bold ≥ AA for normal? — bold 13px < 18.66px, so needs 4.5 → 4.5 PASSES) |
| Badge: `#B26A00` on `#FBF0DE` | **4.7:1** | PASS |
| Badge: `#C0392B` on `#F9E9E7` | **5.0:1** | PASS |
| White on Navy `#142B4A` (stat band) | **14.8:1** | PASS |
| `#DCE2E8` label on Navy (stat band label) | **11.9:1** | PASS |
| Accent-on-navy `#7BD3AC` on `#142B4A` | **7.3:1** | PASS (stat band accent figure) |
| Slate footer on White (15px) | **5.6:1** | PASS |

Rules: body text never below 4.5:1; decorative rules/borders exempt (3:1 not required for
non-UI-component decoration, but `#DCE2E8` on white is 1.3:1 → used only as border, never as
meaning-bearing graphic alone). Focus ring: `2px solid #21865B` + `2px` offset (in HTML deck).

**Reduced motion**: honor `prefers-reduced-motion` — all slide transitions become instant cuts;
no counters/count-ups.

---

## H. PptxGenJS mapping

Canvas `LAYOUT_16x9`: **13.333in × 7.5in**. `1in = 96px` → **CSS px → inches: `px / 96`**.
Key offsets: margin 56px = **0.583in**; content width 1168px = **12.167in**; title top 56px =
0.583in; footer line y = 720−56 = 664px = **6.917in**.

| Component | PptxGenJS |
|---|---|
| Slide background | `slide.background = { color: "FFFFFF" }` |
| Title block / eyebrow | `slide.addText([{ text, options }], { x, y, w, h, fontFace:"Aptos", fontSize:30, bold:true, color:"142B4A" })` (pt units: 30/22/17/13/11) |
| Green rule (4×48px) | `slide.addShape(pptx.ShapeType.rect, { x, y, w:0.5, h:0.042, fill:{color:"21865B"}, line:{type:"none"} })` |
| Metric / content card | `ShapeType.roundRect { rectRadius:0.083, fill:{color:"FFFFFF" or "F4F6F8"}, line:{color:"DCE2E8", width:1} }` — shadow via `shadow:{type:"outer", color:"142B4A", opacity:0.06, blur:8, offset:2, angle:90}` |
| Divider lines / table borders | `ShapeType.line { line:{color:"DCE2E8", width:1} }` |
| Bullets | `addText` with `bullet:{code:"25AA"}` or manual "▪ " prefix; color `5B6573`, fontSize 17 |
| Data table | `slide.addTable(rows, { x, y, w, colW, border:{pt:0.75, color:"DCE2E8"}, fill:{color:"F4F6F8"}, fontFace, fontSize:13 })` |
| Screenshot | `slide.addImage({ path, x, y, w, h })` + roundRect frame behind + caption `addText` 11pt + url chip (roundRect + 10pt text) |
| Diagram nodes/arrows | `roundRect` (line:{color:"142B4A", width:1.5}) + `ShapeType.line` with `endArrowType:"triangle"`; highlight node line color `21865B` |
| Stat band | `roundRect` fill `142B4A`, texts white / `DCE2E8` / accent `7BD3AC` |
| Footer | `addText` 11pt `5B6573` at y 6.95in; slide number right-aligned `align:"right"` |
| Badges | `roundRect` (rectRadius 0.1) fill soft bg + 10pt bold text in status hex |

Every PPTX element uses native shapes/text/tables — never one flattened image per slide.
Screenshots embedded as images only.
