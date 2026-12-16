---
target: landing page
total_score: 22
max_score: 32
na_heuristics: 7,10
p0_count: 2
p1_count: 2
timestamp: 2026-12-08T15-23-03Z
slug: app-templates-landing-html
---
Method: dual-agent (A: explore ses_da9ccf9edffex2m18VArI3TkLh · B: explore ses_da9ccf9edffdScM9k50VUG209f) · browser evidence collected in parent session (sub-agent had no browser tools exposed)

# Critique: `app/templates/landing.html` — InventoryLogix landing page

## Design Health Score

| # | Heuristic | Score | Key Issue |
|---|-----------|-------|-----------|
| 1 | Visibility of System Status | 2/4 | Burger lacks `aria-expanded`, no active-section indication, "Synced 4s ago" is a fake status on a static mock |
| 2 | Match System / Real World | 3/4 | Great domain vocabulary undercut by factual copy errors ("transactions recorded every day", "Averages across production dataset", "Early access" for a live product) |
| 3 | User Control and Freedom | 2/4 | Infinite logo marquee has no pause (WCAG 2.2.2); "Explore live dashboard" delivers a login wall |
| 4 | Consistency and Standards | 3/4 | `.d.up` and `.d.down` are both green; hero vs metrics band render the same data differently; light-theme first paint vs dark default |
| 5 | Error Prevention | 3/4 | No input surfaces; deduct for unverifiable claims and the ambiguous "Explore live dashboard" label |
| 6 | Recognition Rather Than Recall | 3/4 | Nav labels match sections; "Results" → duplicated stats band; zero mention of the forecast/anomaly pages |
| 7 | Flexibility and Efficiency | n/a | Persuade surface: no repeated-use workflow or user data to operate |
| 8 | Aesthetic and Minimalist Design | 3/4 | Clean spacing/type, but ornament load is high: duplicated stats band, marquee, floating chips, grain overlay, glass everywhere, dead quote section |
| 9 | Error Recovery | 2/4 | No error states; dead `#toast`; failed stats query silently renders "0 SKUs" |
| 10 | Help and Documentation | n/a | Marketing surface with no task flow |
| **Total** | | **22/32** | **Acceptable (69%)** — significant improvements needed |

## Design Specificity Verdict

**LLM assessment: half authored, half template.** The page has a genuinely product-specific spine — real DB aggregates in the hero, a dashboard mock with real SKU/warehouse vocabulary (DC-East, "reorder in 2d", velocity bars), disciplined mono numerals for ops data. But the *ambient* layer is 100% interchangeable with any AI/SaaS landing, and the product's three loudest differentiators appear **zero times**: no mention of Prophet/ARIMA forecasting, anomaly detection, or the 180K-row DataCo dataset anywhere on the page.

### The generic-AI-template inventory (what you asked to find)

| # | Generic element | Location | Replacement grounded in this product |
|---|---|---|---|
| 1 | Three.js **particle-network background** (wireframe wave, node constellation, glow blobs) — the signature 2023–25 AI-startup backdrop | `landing.html:25-27`, `auth-bg.js:199-269` | Data-derived visual: animated 14-day movement sparkline sweep (data already in `stats.series`), EOQ cost-curve surface, or DC-to-DC transfer map from the real warehouse table |
| 2 | **Fabricated logo cloud + marquee** — "Trusted by… millions of SKUs" over six invented vendor names, contradicting the hero's own 214-SKU count | `landing.html:104-118` | Delete. Data-provenance strip instead: "Built on the DataCo supply-chain dataset · 180K transactions · SCD Type 2 · `fact_movement_daily`" |
| 3 | **Testimonial-shaped self-quote** — gradient quote mark + avatar chip, brand quoting itself | `landing.html:329-342` | Real mechanic callout: the EOQ formula with one live worked example (D, S, H → Q\*) from the dataset |
| 4 | **Generic 4-card feature grid** — gradient-tile line icons, hover lift + cursor glow | `landing.html:127-170` | Miniature real artifacts per card: 6-point forecast strip, anomaly spike with z-score, EOQ 3D surface thumbnail, star-schema join diagram |
| 5 | **Glassmorphism everywhere** (18px blur, gradient borders, inset highlights on 7 surfaces) | `landing.css:244-277` | One glass surface only; flat panels + hairline rules elsewhere — an ops console, not a SaaS template |
| 6 | **Gradient text on every numeral** — sky→indigo→violet (Tailwind's default violet ramp); **zero copper anywhere** despite the copper/sky brand | `landing.html:79,93-96,279-293`, `landing.css:31-32` | Solid copper for data numerals; gradient reserved for one headline moment; semantic color for risk/growth values |
| 7 | Fake macOS window dots on the mock | `landing.html:184` | Real chrome: warehouse/DC switcher or "DataCo · production" badge |
| 8 | Floating notification pills orbiting the mock | `landing.html:256-269` | Anchor inside the mock as an alerts rail from real `stats.reorder_count` |
| 9 | Duplicated count-up stats band (same 4 numbers as hero, and the counter is **arithmetically broken**) | `landing.html:92-97 vs 275-294` | Delete, or carry the numbers the hero lacks: `stock_health`, `reorder_count`, `open_pos`, `units_today` |
| 10 | Marquee + scroll-wheel cue + ambient float — three generic motion tropes at once | `landing.html:100,107-116`, `landing.css:581-680` | Keep motion only where it explains data (chart draw, bar fills) |
| 11 | Supercharge-class copy — "revenue-ready decisions", "Four engines. One unified platform.", "leaner, faster, smarter" | `landing.html:79,125,350-351` | Name the mechanism: "Know exactly what to reorder, and how much, before the stockout" |
| 12 | Generic 3-step "How it works" (Connect/Calibrate/Automate) claiming ERP/WMS connectors that don't exist | `landing.html:306-324` | The real loop: Ingest (DataCo 180K) → Forecast (Prophet/ARIMA) → Optimize (EOQ Q\*) → Act (PO/reorder) |

**Deterministic scan:** CLI detector (regex-degraded — parser deps not installed, so it is an undercount): 3 findings — `overused-font` (Inter, `landing.html:13`), `bounce-easing` (`landing.css:1488`), `layout-transition: width` (`landing.css:1069`). **Browser overlay (ran successfully, visible in the [Human] tab): 43 anti-patterns**, dominated by `ai-color-palette` (cyan/violet gradients ×~25), `gradient-text` (×11), `dark-glow`, `icon-tile-stack` (×4), `kicker-above-heading` (×4), plus findings the LLM review missed: **`low-contrast` measured at 1.5:1 (white on `#7dd3fc`) and 1.8:1 (white on `#22d3ee`)**, `oversized-h1` (84px/50 chars/66vh), `all-caps-body` (53 chars), `wide-tracking`, `skipped-heading` (h2→h4), `heading-rhythm` ×2. False positives: `overused-font` Inter/Space Grotesk are deliberate brand typography per PRODUCT.md; `kicker-above-heading` is an intentional editorial pattern (4×, stylistic not defective).

The detector and the LLM review **agree** on the core verdict: gradient/glow/icon-tile/glass language is category-interchangeable. The detector **caught** measured contrast failures (1.5:1 — far worse than the review's estimated 2.7:1 on KPI deltas) and heading-structure issues the review missed.

## Overall Impression

The real product keeps breaking through — real SKUs, real DCs, real stats — and then the template layer papers over it: particle background, fake logos, gradient everything, a buttonless finale. The single biggest opportunity: **spend the page on the three things no competitor landing has** (Prophet/ARIMA forecast, anomaly detection, the 180K-row dataset) and delete everything a crypto site could copy-paste.

## What's Working

1. **Real data in the hero.** Live DB aggregates with mono numerals create immediate credibility with a technical buyer — this is the authored spine; everything else should be built to match it.
2. **The dashboard preview (`#preview`) is the emotional peak** — real SKU names, DC-East/DC-West, reorder warnings, animated chart line, "PO #4821 auto-drafted". It's earned, specific, and should be the page's organizing principle.
3. **Typography discipline.** Space Grotesk/Inter/JetBrains Mono applied consistently, mono for all numerics, kicker rule-lines, `text-wrap: balance` — genuinely ops-flavored.

## Priority Issues

**[P0] The final CTA has no action.** `#cta` (`landing.html:345-355`) renders kicker + h2 + sub + note — zero `<a>`/`<button>`; `.cta-form` CSS (`landing.css:1373`) is orphaned. The conversion moment is a dead end and the page's peak-end failure. *Fix:* add the primary "Get started free" button + ghost "Log in", or revive the email capture the CSS already supports. *Suggested command:* **layout**

**[P0] Fabricated social proof and unverifiable trust claims.** Six invented vendor names + "Trusted by… millions of SKUs" (`landing.html:106-114`, contradicts the hero's own SKU count), "SOC 2 Type II", "Free for your first 500 SKUs" (`landing.html:352`), ERP/WMS connectors that don't exist (`landing.html:310`). Violates the no-fabrication product brief and is exactly what a stress tester quotes back at you. *Fix:* delete the logo band; replace the self-quote with a real mechanic callout; strip SOC 2 and the pricing tier; rewrite step 01 around the DataCo ingest. *Suggested command:* **audit**

**[P1] The metrics counter is broken and duplicates the hero.** `data-target="{{ '{:,}'.format(stats.movements) }}"` → `parseFloat("180,342") = 180` → the counter animates to **"180+"** while the hero shows **"180,342"** one screen apart (`landing.html:287, 406-417`). Two contradictory values for one fact. *Fix:* pass a plain integer and format in JS; replace duplicated cells with `stock_health`/`reorder_count`/`open_pos`/`units_today` — or delete the section. *Suggested command:* **harden**

**[P1] The three headline differentiators appear nowhere; feature cards are generic.** Zero occurrences of Prophet/ARIMA, anomaly detection, or DataCo 180K; four interchangeable icon-cards; the preview chart is a hardcoded SVG path while real `stats.series` sits unused in context. *Fix:* swap two feature cards for Forecast and Anomaly with mini real artifacts; wire the chart to real data; add a DataCo provenance strip where the logo band is. *Suggested command:* **adapt**

**[P2] Ambient visual language is category-interchangeable and off-palette.** Particle background, glass on six surfaces, gradient text on every numeral, mac-window dots, floating chips — and no copper anywhere despite the copper/sky identity. Detector agrees: 43 findings, ~25 of them color-palette/gradient/glow. *Fix:* data-derived background; one glass surface; copper for cost/risk numerals and the primary CTA. *Suggested commands:* **shape** + **colorize**

**[P2] Measured contrast failures.** Detector measured **1.5:1** (white on `#7dd3fc` gradient text) and **1.8:1** (white on `#22d3ee` CTA) — both far below 4.5:1; review also found undefined `--success`/`--danger` making KPI deltas ≈2.7:1 on near-black. *Fix:* define the tokens in dark `:root` (`#34d399`/`#fb7185`); never set body text over bright cyan gradient stops. *Suggested command:* **colorize**

**[P3] Micro-defects (bundled):** burger missing `aria-expanded`; dead `#toast`; `id="hero"` missing so the background barely dims on scroll; light-theme first-paint flash; feature cards look clickable but aren't; h2→h4 skipped heading; heading rhythm; all-caps 53-char body line; zero-error stats fallback shows "0 SKUs." *Suggested command:* **polish**

## Persona Red Flags

**Jordan (First-Timer):** "Live OLAP Reports — Star-schema data warehouse pipeline streaming daily fact tables" — three pieces of jargon in one sentence; "Four engines. One unified platform." never says what an engine does; hero lede is a stat dump before any benefit; **"Explore live dashboard" promises a demo and delivers a login form**; the buttonless final CTA leaves him with nowhere to click even when convinced.

**Riley (Stress Tester):** "millions of SKUs" vs the hero's own 214 within one scroll; "SOC 2 Type II" is instantly verifiable-as-false and takes the true stats down with it; counter shows "180+" while hero shows "180,342"; "transactions recorded every day" mislabels a lifetime total; "Synced 4s ago" and hardcoded "3.2% / 98.9%" in a static mock presented as live; ERP/WMS connectors don't exist in the repo; the brand quoting itself in a testimonial slot.

**Casey (Distracted Mobile):** Log in/Sign up hidden behind the burger under 900px (`landing.css:478-480`) — auth CTAs don't exist without opening the menu; the duplicated metrics band costs a full thumb-flick to re-read known numbers; WebGL still runs on mobile (battery/jank for decoration); four full-width cards stack ~4 screens before any product visual; buttonless CTA means thumb-scrolling back up to convert.

## Minor Observations

- `#toast` (`landing.html:372`) is dead code — nothing ever adds `.show`.
- `.cta-form`/`.err`/shake CSS (`landing.css:1373-1426`) is orphaned — a removed email capture left its styles behind.
- `.q-grid` auto-fit minmax stretches a single quote card full-bleed, exaggerating the empty-testimonial look.
- Theme toggle writes two localStorage keys (`theme`, `stockflow-theme`).
- `stats.first_movement`/`last_movement` (real dataset date range) is fetched but never rendered — the cheapest authenticity signal available.
- Positive: asset version params present and consistent with the repo's md5-versioning convention; reduced-motion block covers animations and the JS counter.

## Questions to Consider

1. Why does the highest-intent moment on the page have no button?
2. The hero and metrics band show the same four numbers — what is the second set buying you, and which value does a visitor trust when they disagree ("180,342" vs "180+")?
3. Your three loudest differentiators appear zero times — are you selling the product, or selling generic inventory software and keeping the good stuff for logged-in users?
4. If "SOC 2 Type II," "millions of SKUs," and ERP/WMS connectors aren't literally true, which one does a technical buyer discover first — and what else do they stop believing?
5. You had a copper/sky brand and a real star-schema, and you spent the background on a particle network. What would this page look like if every pixel had to be traceable to a row in `products`?
