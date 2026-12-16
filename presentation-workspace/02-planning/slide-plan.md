# InventoryLogix — Slide Plan (Agent 02, Stage 3)

Contract: `presentation-workspace/01-analysis/DESIGN_BRIEF.md`. Exactly 20 slides, brief sequence.
Palette/layout families: (F1) Cover/divider · (F2) Problem/solution 2-column · (F3) Architecture+DB diagram-led · (F4) Functional module card grid · (F5) Screenshot-led demo · (F6) Testing/results table+metrics · (F7) Closing.
Colors: bg `#FFFFFF`, title `#142B4A`, body `#5B6573`, accent `#21865B` (sparingly), surface `#F4F6F8`, border `#DCE2E8`.

## Narrative Arc
Inventory tracking in mid-sized supply chains is fragmented across spreadsheets, so stock truth, reorder decisions, and audit trails are unreliable (Slides 3–5). InventoryLogix answers with a Flask + PostgreSQL application built on stored procedures, triggers, RBAC, and an SCD Type 2 data warehouse fed by an ETL pipeline (Slides 6–9). The design is then demonstrated module by module through genuine live screenshots — dashboard, inventory, suppliers/POs, movement ledger, reports, EOQ, monitoring (Slides 10–15). Correctness is proven with an executed test suite and security controls (Slide 16), outcomes are summarized as verified implementation highlights rather than invented metrics (Slide 17), and the talk closes with honest limitations, future scope, and a conclusion that follows strictly from demonstrated evidence (Slides 18–19).

## Per-slide word budget
- Slide title: ≤ 9 words (hard).
- Core message: ≤ 20 words.
- Bullets: ≤ 5 bullets, each ≤ 14 words, total slide body ≤ 70 words.
- Visual labels/captions: ≤ 12 words each.
- Speaker notes: 3–4 sentences, off-slide detail only.

---

## Slide-by-slide plan

### Slide 1 — Title: InventoryLogix
- **Core message:** A working inventory logistics optimization dashboard built and tested end-to-end.
- **Bullets:** (none — cover)
- **Visual:** Cover layout — product name, subtitle "Inventory Logistics Optimization Dashboard", MCA project submission line, repo/tech tag row (Flask · PostgreSQL · SCD2 · 847 tests). No stock imagery.
- **Evidence:** Project exists at repo root; `run.py` + `app/__init__.py` (app factory). Test count 847 passed / 1 skipped (verified fact).
- **Layout:** F1 Cover.
- **Speaker notes:** State the submission context: MCA mini-project, Flask + PostgreSQL full-stack application with a data warehouse layer. Name the verification posture upfront — every claim in this deck traces to source code, an executed test, or a live screenshot. Invite evaluators to request the evidence register at the end.

### Slide 2 — Project Overview
- **Core message:** Full-stack web application: Flask backend, PostgreSQL store, warehouse ETL, role-based dashboards.
- **Bullets:**
  - Flask app-factory architecture, modular blueprints
  - PostgreSQL with 84+ stored procedures, 8 triggers
  - SCD2 dimensions plus daily fact tables
  - Viewer / manager / admin role model
  - Seeded with real DataCo operational dataset
- **Visual:** Metric-card row (100 products · 36 suppliers · 10 warehouses · 24,425 movements) + 2-column scope text.
- **Evidence:** `app/database/procedures.sql` (84+ `sp_*`), `app/database/triggers.sql` (8), `app/__init__.py`, seed data (verified facts). Dataset counts verified at intake.
- **Layout:** F2 (with metric strip).
- **Speaker notes:** Emphasize this is not a CRUD demo: the database layer carries business logic in procedures and validation/audit in triggers. The DataCo seed makes every screenshot and report a real-data rendering, not placeholder content. Role model is enforced server-side, not just hidden in the UI.

### Slide 3 — Problem Identification
- **Core message:** Manual inventory tracking breaks stock accuracy, reorder timing, and accountability.
- **Bullets:**
  - Spreadsheet-led stock records drift from physical reality
  - Reorder decisions made without demand visibility
  - No immutable trail of who moved what, when
  - Reporting requires manual aggregation each cycle
  - Multi-warehouse visibility is inconsistent
- **Visual:** 2-column problem list (left: operational pain; right: consequence) — no fake statistics.
- **Evidence:** Framing claim only; must NOT cite numbers. Cross-check with `01-analysis/project-analysis.md` problem section.
- **Layout:** F2.
- **Speaker notes:** Keep this qualitative — no invented market-size or loss percentages. Ground it in the domain: stock-outs, overstock, and unattributable adjustments are the standard failure modes of spreadsheet inventory. The consequence column sets up why an audit trail and automated reorder signal matter.

### Slide 4 — Objectives & Scope
- **Core message:** Objectives are the six capabilities the system actually implements; scope excludes ERP/procurement payment systems.
- **Bullets:**
  - Centralized product, supplier, warehouse master data
  - Stock movement ledger with validation triggers
  - Reorder alerts and EOQ-based purchase suggestions
  - Role-based access with audit logging
  - Star-schema reports over ETL-loaded facts
  - Monitoring page for ETL and system alerts
- **Visual:** Two-column: "Objectives" checklist vs "In scope / Out of scope" table.
- **Evidence:** Implemented per feature matrix in `01-analysis/project-analysis.md`; routes `app/routes/` (products, suppliers, movements, reports, monitoring, eoq).
- **Layout:** F2.
- **Speaker notes:** Distinguish objectives (this deck proves them) from future scope (Slide 18). Out-of-scope items: payment/settlement, supplier portals, mobile apps, multi-tenant SaaS. Every objective listed here appears again only as demonstrated evidence, never as aspiration.

### Slide 5 — Existing System & Limitations
- **Core message:** Prior/artifact approaches stop at record-keeping; they lack warehouse-grade analytics and enforcement.
- **Bullets:**
  - Typical systems store data but enforce few rules
  - Validation often client-side only, bypassable
  - Reporting limited to basic CRUD listings
  - No dimensional history for trend analysis
  - Weak or absent audit accountability
- **Visual:** "Existing approach vs required capability" comparison table (2 columns × 5 rows).
- **Evidence:** Comparative framing; EXTERNAL RESEARCH ONLY if cited — otherwise present as requirements-derived gap analysis tied to our implemented counters (triggers, SCD2, reports). Mark comparison rows as design rationale, not measured benchmarks.
- **Layout:** F2.
- **Speaker notes:** Be explicit that this is a design-requirements comparison, not a benchmarked product evaluation — no competitor was measured. The gap list justifies the specific technical choices shown next: server-side procedures, DB triggers, star schema. If asked for sources, point to the design rationale in the analysis pack, not to third-party claims.

### Slide 6 — Proposed Solution
- **Core message:** One integrated application replaces spreadsheets with enforced transactions, analytics, and role control.
- **Bullets:**
  - All writes routed through `sp_*` stored procedures
  - DB triggers validate stock, prevent negative balance
  - ETL populates SCD2 warehouse for reporting
  - Cached dashboards with advisory-locked ETL
  - Audit triggers record every master-data change
- **Visual:** Solution diagram strip: UI → Flask routes → procedures/triggers → PostgreSQL (OLTP) → ETL → warehouse → reports.
- **Evidence:** `app/database/procedures.sql`, `trg_validate_movement`, `trg_audit_*` (triggers.sql), `migrate.py etl`, advisory lock `_ETL_LOCK_KEY` (verified in AGENTS.md architecture notes).
- **Layout:** F2 (with horizontal flow strip).
- **Speaker notes:** The core architectural claim: business rules live in the database, so no client can bypass validation. ETL is non-blocking and guarded by a Postgres advisory lock, so concurrent runs skip rather than corrupt. Caching layers (products, EOQ, reports TTL) exist because reports read pre-aggregated fact tables.

### Slide 7 — Technology Stack
- **Core message:** Mature, conventional stack chosen for reliability and evaluator transparency.
- **Bullets:**
  - Backend: Python 3.14, Flask application factory
  - Database: PostgreSQL (Supabase-hosted), Alembic migrations
  - Frontend: Jinja2 templates, vanilla JS
  - Visualization: Chart.js, Plotly (lazy-loaded)
  - Motion/3D: GSAP, Three.js (themed, adaptive)
- **Visual:** Stack table (Layer | Technology | Role) — 5 rows; plus security row: CSP nonces, rate limiting.
- **Evidence:** `requirements.txt`, `app/templates/base.html` (CDN scripts), `app/config/`, AGENTS.md security notes.
- **Layout:** F2 (table variant).
- **Speaker notes:** Justify choices briefly: Flask for a lightweight app-factory codebase, PostgreSQL for stored procedures and window functions, vanilla JS to avoid a build pipeline. Plotly loads only on dashboard/EOQ pages — a deliberate payload decision. Security headers (CSP nonces per request) are part of the stack, not an afterthought.

### Slide 8 — System Architecture
- **Core message:** Layered architecture: browser → templates/JS → Flask routes/services → procedures → PostgreSQL, with ETL feeding the warehouse.
- **Bullets:** (labels only — diagram carries the content)
  - Presentation, application, data-access, warehouse layers
  - Request path uses parameterized stored procedures
  - Background ETL + optional job queue worker
- **Visual:** **DIAGRAM 1 (build)** — see Diagram Plan.
- **Evidence:** Real routes from `app/routes/*`, real procedure names from `procedures.sql`, `app/services/`, `app/worker.py` / job queue flag (verify job-queue file path — UNVERIFIED until checked).
- **Layout:** F3.
- **Speaker notes:** Walk one request end-to-end: template render → route handler → `sp_*` call → trigger validation → response envelope `{success, data, error}`. Note caching sits at the service layer (60s context processor, 300s dashboard, 3600s reports). ETL runs in a thread or the optional worker, guarded by the advisory lock.

### Slide 9 — Database Design
- **Core message:** Normalized OLTP schema plus an SCD2 star schema connected by SKU and daily facts.
- **Bullets:**
  - OLTP: products, suppliers, warehouses, movements, POs
  - SCD2: dim_product, dim_supplier, dim_warehouse (validity dates)
  - Facts: fact_movement_daily, fact_inventory_daily
  - Reports join facts to dims via `dp.sku = p.sku`
  - 84+ procedures own all create/update logic
- **Visual:** **DIAGRAM 2 (build)** — see Diagram Plan.
- **Evidence:** `app/database/procedures.sql`, warehouse definitions in `migrate.py` / warehouse SQL (verify exact file — UNVERIFIED), AGENTS.md note: `dim_product` has NO `product_id`/`name` columns.
- **Layout:** F3.
- **Speaker notes:** Stress SCD Type 2: dimension rows carry validity windows so historical reports reflect the product as it was. The join caution is real — facts link to `dim_product` by `sku`, not by `product_id`, which is a common mistake when reading this schema. All DML goes through procedures; triggers enforce validation and audit on top.

### Slide 10 — Functional Modules Overview
- **Core message:** Eight implemented modules cover master data, transactions, planning, analytics, and operations.
- **Bullets / cards (8):** Authentication & RBAC · Products · Suppliers · Purchase Orders · Movements & Receipts · Reports · EOQ / Reorder · Monitoring & Alerts
- **Visual:** Card grid (F4) — each card: module name + one capability line + "Implemented" tag.
- **Evidence:** Route modules under `app/routes/` (each card maps to a blueprint — verify exact blueprint filenames before build, UNVERIFIED). Feature matrix in `01-analysis/project-analysis.md`.
- **Layout:** F4.
- **Speaker notes:** This is the map for Slides 11–14: three demo slides cover the transactional modules, Slide 15 the workflow, Slide 16 testing. Flag explicitly that EOQ sensitivity (3D surface) is implemented behind `/ai/eoq/sensitivity`, while any AI features beyond that must be classified per the feature matrix — implemented vs partial vs future. Do not claim any card that the matrix does not mark implemented.

### Slide 11 — Dashboard & Application Interface
- **Core message:** The live application presents themed, role-aware dashboards with real seeded data.
- **Bullets:**
  - Dark-default theme, persistent light/dark toggle
  - Batched dashboard queries with 300s cache
  - Chart.js widgets over live movement data
  - Login-gated; role visible in navigation
- **Visual:** Screenshot: `02-dashboard.png` (primary, device-framed) + `01-login.png` (small inset).
- **Evidence:** Screenshots `04-evidence/screenshots/02-dashboard.png`, `01-login.png`; caching values from AGENTS.md (verify current TTLs in source — UNVERIFIED, AGENTS notes may drift).
- **Layout:** F5.
- **Speaker notes:** Point out the numbers on screen are DataCo-seeded — 24,425 movements across 10 warehouses — so charts reflect real distributions. Login enforces session-only cookies (no persistent remember cookie) — a deliberate security choice. The dashboard batches queries (reduced sequential query count) and caches, which is why repeat loads feel instant.

### Slide 12 — Inventory & Product Management
- **Core message:** Products are created, edited, and alerted through validated forms backed by procedures.
- **Bullets:**
  - Product CRUD via `sp_product_list` and sibling procedures
  - Form validation mirrored by DB-side rules
  - Reorder point flags 20 below-ROP SKUs
  - Below-ROP surfaced on reorder-alerts page
- **Visual:** Two screenshots: `05-product-form.png` (primary) + `08-reorder-alerts.png` (inset) + `03-inventory-ledger.png` strip.
- **Evidence:** Screenshots 05, 08, 03; `procedures.sql` product procedures; verified fact: 20 below-ROP SKUs.
- **Layout:** F5.
- **Speaker notes:** The reorder count is a real query result over seeded data, not a static number. Product edits fire audit triggers, so master-data changes are attributable. The inventory ledger view shows running stock computed server-side, preventing the drift a spreadsheet would accumulate.

### Slide 13 — Supplier & Purchase Order Management
- **Core message:** Supplier and PO lifecycles are managed end-to-end with status transitions and procurement views.
- **Bullets:**
  - Supplier master with SCD2 history in warehouse
  - PO creation and status updates via `sp_po_update_status`
  - Procurement queue groups open purchasing work
  - Goods receipts close the PO cycle (38 receipts)
- **Visual:** Screenshots: `06-suppliers.png` + `07-purchase-orders.png` + `09-procurement-queue.png` (3-up strip).
- **Evidence:** Screenshots 06, 07, 09; `sp_po_update_status` (AGENTS.md example); verified facts: 87 POs, 38 goods receipts, 36 suppliers.
- **Layout:** F5 (multi-screenshot strip).
- **Speaker notes:** 87 purchase orders and 38 goods receipts are seeded transactional volumes, so status transitions can be demonstrated on genuine records. Supplier dimension uses SCD2, enabling supplier-performance reports without mutating history. Status changes are procedure-driven and audit-logged.

### Slide 14 — Inventory Tracking & Movement
- **Core message:** Every stock movement is validated at write time and totals ₹2.31 Cr outward value.
- **Bullets:**
  - Movement form posts to `sp_movement_create`
  - Trigger rejects invalid FK or negative stock
  - 24,425 movements across IN/OUT/adjustment types
  - OUT movement value ≈ ₹2.31 Cr (seeded data)
  - Audit trigger records actor and timestamp
- **Visual:** Screenshots: `11-movement-form.png` (primary) + `10-movements.png` (ledger inset).
- **Evidence:** Screenshots 11, 10; `trg_validate_movement`, `sp_movement_create`; verified facts: 24,425 movements, ~₹2.31 Cr OUT value.
- **Layout:** F5.
- **Speaker notes:** The trigger is the security story: it validates foreign keys and blocks negative stock in the database, so even a direct SQL write cannot corrupt balances. ₹2.31 Cr is cumulative outward movement value over the seeded dataset — a data-volume indicator, not revenue. Mention rate limiting (movements 60/min) as the abuse control on this write path.

### Slide 15 — Application Workflow
- **Core message:** A single authenticated flow connects login → transaction → validation → warehouse → report.
- **Bullets:** (diagram step labels)
  - Authenticate, resolve role, open session
  - Submit form → route → stored procedure
  - Trigger validates; audit row written
  - ETL loads facts and SCD2 dims
  - Reports render from star-schema queries
- **Visual:** **DIAGRAM 3 (build)** — see Diagram Plan.
- **Evidence:** Route handlers in `app/routes/`, `migrate.py etl`, report queries in reports module (verify exact report query file — UNVERIFIED), `tests/` covering each step.
- **Layout:** F3.
- **Speaker notes:** Follow one concrete journey: manager logs in, records an OUT movement, trigger validates stock, ETL later folds the movement into `fact_movement_daily`, and the reports page reads it back. This closes the loop between OLTP and analytics. Tests assert each handoff, which is what Slide 16 quantifies.

### Slide 16 — Software Testing & Validation
- **Core message:** 847 executed tests passing (1 skipped) validate auth, RBAC, API, security, services, caching, ETL, and reports.
- **Bullets:**
  - 847 passed, 1 skipped (executed suite)
  - Coverage: auth, RBAC, REST API, security helpers
  - Service validation, caching, ETL pipelines tested
  - Report fact-table endpoints tested
  - Dedicated `inventory_db_test` database isolation
- **Visual:** Metric cards (847 passed · 1 skipped) + test-category table (6 rows) + evidence footnote naming `tests/`.
- **Evidence:** Executed pytest run — **Agent 04 must re-run `pytest` and capture terminal output** (UNVERIFIED until re-run); `tests/conftest.py` isolation rules; `tests/test_reports_fact.py`.
- **Layout:** F6.
- **Speaker notes:** The suite runs against a dedicated test database with guardrails that refuse non-`_test` database names — a safety design worth mentioning. Categories shown are from the actual test files, not a coverage percentage; do not state a coverage % unless a measured one is captured. The single skipped test should be named honestly if asked.

### Slide 17 — Results & Implementation Highlights
- **Core message:** Demonstrated results: full module coverage, real-data dashboards, enforced security, and a green test suite.
- **Bullets:**
  - 20 screenshots of the live, running application
  - 100 products, 36 suppliers, 10 warehouses seeded
  - 84+ procedures, 8 triggers enforcing integrity
  - CSP nonces, rate limits, RBAC across roles
  - ETL with advisory lock; reports from fact tables
- **Visual:** Metric-card grid (F6): 847 tests · 84+ procedures · 24,425 movements · 20 screenshots · plus `12-reports-overview.png` and `17-reports-inventory-health.png` insets.
- **Evidence:** All figures from verified fact list; screenshots 12, 17; AGENTS.md security/performance notes.
- **Layout:** F6.
- **Speaker notes:** Frame these as implementation facts, not business impact — no ROI, cost-saving, or accuracy-improvement percentages are claimed because none were measured. Report pages (overview, inventory health) prove the warehouse path renders genuine aggregated data. Security controls listed here were verified in configuration and code, not penetration-tested.

### Slide 18 — Limitations & Future Scope
- **Core message:** Honest boundary: demo-scale deployment, single-node ETL, and clearly labeled future work.
- **Bullets:**
  - Demo deployment; no horizontal scaling tested
  - ETL single-node thread/job queue, not distributed
  - EOQ assumes constant demand; no ML forecasting
  - Future: mobile client, supplier self-service portal
  - Future: alerting integrations beyond email/Slack
- **Visual:** Two-column table: "Current limitation" | "Future scope" (5 rows) — future rows visually tagged.
- **Evidence:** Limitations derived from architecture (verify alert_notifier channels actually implemented — AGENTS.md says email/Slack/webhook routing exists via `app/services/alert_notifier.py`, so reclassify that bullet if verified). ML forecasting genuinely absent.
- **Layout:** F2.
- **Speaker notes:** Evaluators reward honesty — present limitations as known engineering trade-offs, not failures. EOQ is a classical deterministic model; no machine-learning forecasting is implemented, and saying so preempts a common question. If alert routing to Slack/webhook is confirmed in source, move it from future to implemented before final build.

### Slide 19 — Conclusion
- **Core message:** InventoryLogix delivers a tested, evidence-backed system that solves the stated inventory problems.
- **Bullets:**
  - Problem addressed by procedures, triggers, warehouse
  - All six objectives demonstrated live
  - 847 tests confirm behavioral correctness
  - Security and RBAC enforced server-side
  - Evidence register documents every claim
- **Visual:** Recap strip: three mini-metrics (847 tests · 84+ procedures · 20 live screenshots) + one-line takeaway.
- **Evidence:** Summation of Slides 4, 8, 9, 16 — no new claims introduced.
- **Layout:** F7-adjacent (F2 recap).
- **Speaker notes:** Tie back explicitly to Slide 4 objectives — each was shown, none merely promised. The conclusion rests only on demonstrated results: screenshots, executed tests, and source-verified procedures. Close by offering the evidence register and a live walkthrough if evaluators want to probe further.

### Slide 20 — Thank You / Questions
- **Core message:** Thank you — questions invited.
- **Bullets:** (none) — "Thank You" + "Questions?" + contact/submission line.
- **Visual:** Minimal closing layout, accent rule only.
- **Evidence:** None required.
- **Layout:** F7 Closing.
- **Speaker notes:** Prepare answers for three likely questions: why stored procedures over ORM logic, how SCD2 differs from overwrite snapshots, and what the 1 skipped test is. Direct detail questions to the evidence register.

---

## Evidence Requirements Table

| # | Claim | Source | Verification method | Slide |
|---|-------|--------|--------------------|-------|
| E1 | Flask app-factory architecture | `run.py`, `app/__init__.py` | Read source | 1,2,7 |
| E2 | 84+ stored procedures `sp_*` | `app/database/procedures.sql` | Count `CREATE ... FUNCTION`/`PROCEDURE` | 2,6,9,17 |
| E3 | 8 triggers (validate + audit) | `app/database/triggers.sql` | Count trigger definitions | 2,6,17 |
| E4 | Roles viewer/manager/admin | `app/` auth/RBAC code + `tests/` | Source read + test names | 2,4,17 |
| E5 | SCD2 dims + 2 fact tables | warehouse DDL (file: verify — UNVERIFIED) | Locate DDL, confirm validity-date columns | 2,9 |
| E6 | ETL pipeline + advisory lock | `migrate.py etl`, `_ETL_LOCK_KEY` | Source read; grep lock key | 6,8,15 |
| E7 | 847 passed / 1 skipped tests | executed `pytest` run | **Re-run suite, capture output (Agent 04) — UNVERIFIED** | 1,16,17,19 |
| E8 | 100 products, 36 suppliers, 10 warehouses | seed data script (verify file — UNVERIFIED) | Count seed rows or query DB | 2,17 |
| E9 | 24,425 movements | DB query on movements table | `SELECT COUNT(*)` (Agent 04) | 2,14,17 |
| E10 | 87 POs, 38 goods receipts | DB query on PO/receipt tables | `SELECT COUNT(*)` (Agent 04) | 13 |
| E11 | 20 below-ROP SKUs | reorder-alerts query / `08-reload` screenshot | Screenshot + query (Agent 04) | 12 |
| E12 | OUT movement value ≈ ₹2.31 Cr | movements aggregate query | `SELECT SUM(...)` (Agent 04) | 14 |
| E13 | `trg_validate_movement` blocks negative stock | `app/database/triggers.sql` | Source read | 6,14 |
| E14 | CSP nonces, rate limits | `app/` security middleware + AGENTS.md | Source read | 7,17 |
| E15 | Cache TTLs (60/300/3600s) | config/routes | Source read — AGENTS.md may drift (UNVERIFIED) | 11 |
| E16 | Plotly lazy-loaded (dashboard, EOQ) | `app/templates/base.html`, route templates | Source read | 7 |
| E17 | Live screenshots 01–20 | `presentation-workspace/04-evidence/screenshots/` | File exists + visual check | 11–14,17 |
| E18 | Test DB isolation (`_test` suffix guard) | `tests/conftest.py` | Source read | 16 |
| E19 | Report queries join facts via `dp.sku = p.sku` | reports module source (file: verify — UNVERIFIED) | Source read | 9,15 |
| E20 | Alert routing email/Slack/webhook | `app/services/alert_notifier.py` | Source read — reclassify if absent (UNVERIFIED) | 18 |
| E21 | Job queue worker (`app/worker.py`) | AGENTS.md notes | Verify file exists (UNVERIFIED) | 8 |
| E22 | Response envelope `{success,data,error}` | API routes | Source read + test | 8 |

## Screenshot Plan (19 captured PNGs → slides)

| Order | File | Slide | Proves |
|---|---|---|---|
| 1 | `01-login.png` | 11 (inset) | Auth gate exists; themed login page |
| 2 | `02-dashboard.png` | 11 (primary) | Live dashboard renders seeded metrics/charts |
| 3 | `03-inventory-ledger.png` | 12 (strip) | Inventory ledger view reads real stock data |
| 4 | `05-product-form.png` | 12 (primary) | Product creation form works against procedures |
| 5 | `06-suppliers.png` | 13 | Supplier master management screen |
| 6 | `07-purchase-orders.png` | 13 | PO list with status transitions |
| 7 | `08-reorder-alerts.png` | 12 (inset) | 20 below-ROP SKUs surfaced to user |
| 8 | `09-procurement-queue.png` | 13 | Procurement work grouping |
| 9 | `10-movements.png` | 14 (inset) | Movement ledger with 24,425 records viewable |
| 10 | `11-movement-form.png` | 14 (primary) | Movement entry path that triggers validation |
| 11 | `12-reports-overview.png` | 17 (inset) | Star-schema reports render aggregated facts |
| 12 | `13-reports-warehouse.png` | 10 or 17 (spare) | Per-warehouse reporting (use if a slide needs a 4th) |
| 13 | `14-reports-supplier.png` | 10 or 17 (spare) | Supplier-dimension reporting (SCD2 payoff) |
| 14 | `15-reports-procurement.png` | 10 or 17 (spare) | Procurement analytics from fact tables |
| 15 | `16-reports-sales.png` | 10 or 17 (spare) | Sales-side fact reporting |
| 16 | `17-reports-inventory-health.png` | 17 (inset) | Inventory health analytics live |
| 17 | `18-eoq.png` | 10 (module card) | EOQ calculation/3D sensitivity page exists |
| 18 | `19-warehouses.png` | 10 (module card) | Warehouse master management |
| 19 | `20-monitoring.png` | 10 (module card) | ETL/DB monitoring page operational |

(Slides 12–16 report screenshots are shown as a 3-up strip on Slide 17 or Slide 10 cards — assign at design time, keep total visible ≤ 6 per slide.)

## Diagram Plan (3 diagrams to build)

**Diagram 1 — System Architecture (Slide 8).** Horizontal layered flow, exact real entities:
1. *Client layer:* Browser — Jinja2 templates, vanilla JS, Chart.js/Plotly/GSAP/Three.js.
2. *Security edge:* CSP nonces, rate limits (auth 10/min login, 5/min register; API writes 30/min; movements 60/min), session cookies.
3. *Application layer:* Flask app factory (`app/__init__.py`) → route blueprints (`app/routes/`: auth, products, suppliers, POs, movements, reports, eoq, monitoring) → `app/services/` (caching, alert_notifier).
4. *Data-access layer:* parameterized calls to `sp_*` procedures; triggers `trg_validate_movement`, `trg_audit_*`.
5. *Storage:* PostgreSQL (Supabase) — OLTP tables + `job_queue` table.
6. *Warehouse path:* ETL (`migrate.py etl`, advisory lock `_ETL_LOCK_KEY`) → `dim_product` / `dim_supplier` / `dim_warehouse` (SCD2) + `fact_movement_daily` / `fact_inventory_daily`.
7. *Feedback:* monitoring page reads ETL status + DB stats; alerts → email/Slack/webhook.

**Diagram 2 — Database ER (Slide 9).** Two zones side by side:
- *OLTP zone:* `products` (SKU PK) ↔ `suppliers` ↔ `purchase_orders` → `goods_receipts`; `movements` (FK product, warehouse, type IN/OUT); `users` (role: viewer/manager/admin); `audit` tables. Note: all writes via `sp_*`, validation via triggers.
- *Warehouse zone:* `dim_product` (SKU + validity dates), `dim_supplier`, `dim_warehouse` (SCD2); `fact_movement_daily`, `fact_inventory_daily` (grain: SKU × warehouse × day).
- *Join line:* `fact_movement_daily.sku = dim_product.sku` (explicitly NOT `product_id` — `dim_product` has no `product_id`/`name` columns).

**Diagram 3 — Application Workflow (Slide 15).** Vertical/lateral 7-step swimlane:
1. User authenticates → role resolved (viewer/manager/admin).
2. Form submit → Flask route → JSON envelope `{success, data, error}`.
3. Route calls `sp_*` procedure (e.g., `sp_movement_create` / `sp_po_update_status`).
4. Trigger validates FK + non-negative stock; audit row written.
5. Response rendered (cached where applicable: products, EOQ, dashboard, reports).
6. ETL (thread or worker, advisory-locked) loads facts + SCD2 dims.
7. Reports page queries star schema (`dp.sku = p.sku`) → chart rendering; monitoring page surfaces ETL/alert state.

## Claims to EXCLUDE

1. **No performance benchmarks** (response times, QPS, p95) — never measured/reported.
2. **No coverage percentage** unless a coverage run is captured — only test counts (847/1).
3. **No ROI, cost-saving, stock-accuracy %, or productivity claims** — no business study exists.
4. **No "AI-powered" claims** beyond the literal EOQ sensitivity endpoint path `/ai/eoq/sensitivity` — no ML model is implemented.
5. **No competitor comparison as measured fact** — Slide 5 stays requirements-based.
6. **No multi-user concurrency or scalability claims** — single-node demo only.
7. **No penetration-test / security-audit claims** — controls are configuration/code-verified only.
8. **No market-size / industry statistics** — external research is explanation only, never proof.
9. **No feature from the feature matrix marked "planned/partial" shown as done** (check matrix before Slides 10, 18).
10. **No `.env` values, credentials, keys, or Supabase connection strings** anywhere.
11. **No numbers outside the verified list** (100/36/10/24,425/87/38/20/₹2.31 Cr/84+/8/847/1) without an UNVERIFIED tag + check instruction.

## Pre-build checks for Agent 04 (evidence gaps)
- Re-run `pytest`; capture exact pass/skip counts and name the skipped test (E7).
- Run DB count queries for E9–E12 to confirm the verified figures still hold against the live seed.
- Locate warehouse DDL file for E5 and confirm SCD2 validity-date columns.
- Confirm `app/worker.py` exists (E21) and `alert_notifier.py` channels (E20).
- Confirm current cache TTLs in source (E15) — AGENTS.md values may have drifted.
- Confirm blueprint filenames under `app/routes/` for Slide 10 cards.
- Classify every Slide 10/18 item against `01-analysis/project-analysis.md` feature matrix (Implemented / Partial / Future).
