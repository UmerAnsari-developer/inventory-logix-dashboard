# InventoryLogix — Evidence Register (Agent 04)

**Compiled:** 2026-12-14 · **Repository:** working tree at `git HEAD fb921bc77931c259c31ea780dd7f4d0c91c1a371` (2026-12-06) · **Python:** 3.14.5

**Method:** every row was checked the same day against (a) repository source, (b) the live
local PostgreSQL database (`inventory_db`, read-only `SELECT`), (c) an executed `pytest`
run, or (d) an opened screenshot file. Nothing is inferred from memory.

**Status key:** `Verified` = evidence found and matches the claim · `Partially verified` =
evidence found but the claim needs wording/nuance · `Unverified` = no supporting evidence
found, or evidence contradicts the claim.

**Raw test evidence:** `research/pytest-run.txt` (run 1), `research/pytest-run-2.txt`
(run 2, clean), `research/pytest-rerun-failed.txt` (isolated failure re-run).

> **Headline correction for Slides 1 / 16 / 17 / 19:** the "847 passed / 1 skipped"
> figure was **not reproduced**. Best clean run = **1 failed, 846 passed, 1 skipped
> (848 collected)**. See rows R-74…R-78.

---

## Slides 1–5 — Cover, overview, problem, objectives, prior art

| Claim | Evidence source | Location (file:line / route / test) | Verification | Status | Slide |
|---|---|---|---|---|---|
| R-01 Application exists as a runnable Flask project | Source | `run.py`; `app/__init__.py` (`create_app()` factory) | Read | Verified | 1, 7 |
| R-02 Stack is Flask + PostgreSQL full-stack app | Source | `requirements.txt` (`flask>=3.0`, `psycopg2-binary`); `app/database/*.sql` | Read | Verified | 1, 7 |
| R-03 "847 tests" on cover tag row | Executed test run | `research/pytest-run-2.txt` → `1 failed, 846 passed, 1 skipped` | Re-ran suite twice | **Unverified** (claim not reproducible; use 846 passed / 1 failed / 1 skipped) | 1, 16, 17, 19 |
| R-04 Tag "SCD2" is accurate for the warehouse layer | Source + DB | `app/database/warehouse.sql:19-20, 40-41, 57` (`valid_from`/`valid_to`); `dim_*_scd` rows 470/161/151 | Read + `SELECT COUNT(*)` | Partially verified (SCD2 lives in `dim_*_scd` only — see R-14) | 1, 9 |
| R-05 App-factory architecture with modular blueprints | Source | `app/__init__.py:286-302` (15 `register_blueprint` calls) | Read | Verified | 2 |
| R-06 "PostgreSQL with 84+ stored procedures" | Source + DB | `app/database/procedures.sql` = **90** `CREATE FUNCTION` statements / **82** unique names; `pg_proc` `sp_%` = 128 | Text scan + catalogue query | Verified (≥84 holds) | 2, 6, 9, 17 |
| R-07 "8 triggers" | Source | `app/database/triggers.sql` = **10** `CREATE TRIGGER` | Text scan | **Partially verified — understated; actual 10** | 2, 6, 17 |
| R-08 "SCD2 dimensions plus daily fact tables" | Source | `warehouse.sql` (SCD tables); `schema.sql:261-281` (`fact_movement_daily`, `fact_inventory_daily`) | Read | Verified (with R-14 nuance) | 2, 9 |
| R-09 Viewer / manager / admin role model | Source + DB | `app/security/` (`WRITE_ROLES`, `write_roles_required`, `roles_required`); users by role admin 1 / manager 2 / viewer 4 | Read + query | Verified | 2, 4, 17 |
| R-10 "Seeded with real DataCo operational dataset" | Docs (secondary) | `docs/project-analysis/Evidence_Register.md:43` ("DataCo CSV or deterministic synthetic fallback"); CSV is gitignored (`.gitignore:73`) | Read; CSV not present to inspect | Partially verified (dataset provenance documented but source CSV absent from repo — say "DataCo-derived seed", not "180K live rows") | 2 |
| R-11 100 products | DB query | `SELECT COUNT(*) FROM products` = **100** (2026-12-14) | Executed | Verified | 2, 17 |
| R-12 36 suppliers | DB query | `SELECT COUNT(*) FROM suppliers` = **36** | Executed | Verified | 2, 13, 17 |
| R-13 "10 warehouses" | DB query | `warehouses` table = **13 rows**; `dim_warehouse` = **10**; UI shows 10 cards (`19-warehouses.png`) | Executed + screenshot | Partially verified — say "10 active warehouses" (UI/dim) or disclose 13 master rows | 2, 11, 17 |
| R-14 SCD2 validity columns on the *live* dims | Source | `schema.sql:243-259` `dim_product`/`dim_supplier` have **no** `valid_from`/`valid_to`; validity columns exist only on `dim_*_scd` (`warehouse.sql:9-83`) | Read | Partially verified — SCD2 claim must name `dim_*_scd` tables | 2, 9, 13 |
| R-15 24,425 movements | DB query | `SELECT COUNT(*) FROM movements` = **24,425** (OUT 15,378 / IN 4,532 / ADJUSTMENT 2,300 / RETURN 2,215) | Executed | Verified | 2, 14, 17 |
| R-16 Slide 3 problem framing carries no numbers | Slide plan | `02-planning/slide-plan.md:42-53` ("no fake statistics") | Read | Verified (compliance requirement, not a measured claim) | 3 |
| R-17 Slide 3 cross-check against `01-analysis/project-analysis.md` | File check | `01-analysis/project-analysis.md` **does not exist**; nearest equivalent is `docs/project-analysis/Project_Analysis.md` | Path check | **Unverified as specified** — repoint to `docs/project-analysis/Project_Analysis.md:63-88` (Business Problem / Business Need) | 3, 4, 10, 18 |
| R-18 "Implemented per feature matrix" (Slide 4) | File check | Feature-matrix table not present as a standalone matrix; implemented-feature list is `docs/project-analysis/Project_Analysis.md:133-170` ("Features (Implemented)") | Read | Partially verified — cite §9 Features (Implemented), not a matrix | 4, 10, 18 |
| R-19 Routes exist for products / suppliers / movements / reports / monitoring / EOQ | Source | `app/routes/ui.py` (single 160 KB blueprint) holds all six route groups; `app/routes/ai.py` (`/ai`) | Read | Verified as routes; **module-per-blueprint wording is wrong** (see R-45) | 4, 10 |
| R-20 Slide 5 is a requirements gap analysis, not a benchmark | Slide plan | `02-planning/slide-plan.md:69-80`; Claims-to-Exclude #5 (`:349`) | Read | Verified (no competitor measured) | 5 |

## Slides 6–9 — Solution, stack, architecture, database

| Claim | Evidence source | Location (file:line / route / test) | Verification | Status | Slide |
|---|---|---|---|---|---|
| R-21 "All writes routed through `sp_*` stored procedures" | Source | `app/database/procedures.sql` (90 functions); routes call `sp_*` (e.g. `sp_product_list`, `sp_movement_create`) | Read | Verified | 6, 9 |
| R-22 `trg_validate_movement` raises on invalid FK | Source | `app/database/triggers.sql:252` (`RAISE` on FK failure) | Read | Verified | 6, 14 |
| R-23 `trg_validate_movement` blocks negative stock | Source | `app/database/triggers.sql:256, 259` (negative-balance `RAISE`) | Read | Verified | 6, 14 |
| R-24 Audit triggers on master data | Source | `trg_product_audit`, `trg_supplier_audit`, `trg_po_audit` in `triggers.sql` | Read | Verified | 6, 12 |
| R-25 ETL populates the warehouse | Source | `app/database/etl.py`; `migrate.py:128 run_etl()` | Read | Verified | 6, 8, 15 |
| R-26 ETL guarded by a Postgres advisory lock | Source | `app/database/etl.py:35 _ETL_LOCK_KEY = 774001`; lock acquire/release ~`:493-496` | Read | Verified | 6, 8, 15, 17 |
| R-27 Backend "Python 3.14, Flask application factory" | Runtime | `python --version` → 3.14.5; `run.py` | Executed | Verified | 7 |
| R-28 "Alembic migrations" | Source | `flask-migrate` present in `requirements.txt`; prior audit says "never wired" (`docs/project-analysis/Evidence_Register.md:29`) | Read | **Partially verified** — package declared, migration run not demonstrated; runtime bootstrap is the real path | 7 |
| R-29 Frontend "Jinja2 templates, vanilla JS" | Source | `app/templates/` (75+ templates); `app/static/js/` non-bundled scripts, no build config | Read | Verified | 7 |
| R-30 Chart.js is loaded globally | Source | `app/templates/base.html` (vendored `chart.umd` + `chartjs-plugin-datalabels`) | Read | Verified | 7 |
| R-31 Plotly lazy-loaded (dashboard + EOQ only) | Source | `app/templates/dashboard.html:5` and `app/templates/eoq_calculator.html:5` are the **only** templates loading `js/vendor/plotly-2.27.0.min.js`; `base.html` does not | Read | Verified | 7 |
| R-32 GSAP and Three.js present and themed | Source | `base.html` (GSAP + ScrollTrigger vendored; import map `:14` → `js/vendor/three.module.js`); `app/static/js/auth-bg.js:4`, `saas-animations.js` | Read | Verified | 7 |
| R-33 CSP nonce generated per request | Source | `app/security/headers.py:19` `g.csp_nonce = secrets.token_urlsafe(24)` | Read | Verified | 7, 17 |
| R-34 CSP `script-src` uses the nonce | Source | `app/security/headers.py:41` `script-src 'self' {nonce_src}` | Read | Verified | 7, 17 |
| R-35 Rate limit: login 10/min | Source | `app/routes/auth.py:17` | Read | Verified | 7, 17 |
| R-36 Rate limit: register 5/min | Source | `app/routes/auth.py:61` | Read | Verified | 7, 17 |
| R-37 Rate limit: API writes 30/min | Source | `app/routes/api.py:293, 314, 378` | Read | Verified | 7, 17 |
| R-38 Rate limit: movements 60/min | Source | `app/routes/api.py:568, 586` | Read | Verified | 7, 14, 17 |
| R-39 107 registered routes across 5 route modules + 10 admin blueprints | Source | counts: `ui.py` 34, `api.py` 27, `auth.py` 7, `ai.py` 1, `openapi.py` 1, admin package 37; registered at `app/__init__.py:287-302` | Read (route scan) | Verified | 8, 10 |
| R-40 Request path uses parameterized stored procedures | Source | `procedures.sql` + `tests/test_api.py` (envelope assertions) | Read | Verified | 8 |
| R-41 Background ETL + optional job-queue worker (E21) | Source | `app/worker.py` exists (5,690 bytes); `job_queue` table present in DB | File check + query | **Verified** (was UNVERIFIED) | 8, 18 |
| R-42 Response envelope `{success, data, error}` (E22) | Test | `tests/test_api.py:8` asserts `["success"] is True`; envelope shape in API routes | Read + executed suite | Verified | 8, 15 |
| R-43 Cache TTLs 60 / 300 / 3600 s (E15) | Source | `app/utils/cache.py:126-137`: products 300, suppliers 300, dashboard 300, reports 3600, monitoring 60, replenishment 300, users 300 | Read | Verified for these keys; **the separate "60s context processor" claim not located** → do not state it | 8, 11 |
| R-44 Dashboard query batching claim | Prior audit (secondary) | `docs/project-analysis/Project_Analysis.md:694` marks "14→11" as **Partial** (13 total calls) | Read | Partially verified — say "batched", not a specific query-count reduction | 11 |
| R-45 Each Slide-10 module maps to its own blueprint | Source | Only 5 route modules exist (`ai.py`, `api.py`, `auth.py`, `openapi.py`, `ui.py`); products/suppliers/POs/movements/reports/monitoring are route groups **inside `ui.py`** | Read | **Unverified as stated** — describe modules as route groups, not blueprints | 10 |
| R-46 OLTP tables: products, suppliers, warehouses, movements, POs | Source | `app/database/schema.sql` | Read | Verified | 9 |
| R-47 Facts join dims via `dp.sku = p.sku` (E19) | Source | `app/routes/ui.py:1666, 1827, 1866`; `app/database/etl.py:227, 259` | Read | Verified (file located: `ui.py`, was UNVERIFIED) | 9, 15 |
| R-48 "`dim_product` has NO `product_id`/`name` columns" | Source | `schema.sql:243-250`: key is `product_key` (no `product_id`) but **`product_name` exists** | Read | **Partially verified — the "`name`" half is false**; keep only the `product_id` caution | 9 |
| R-49 Warehouse DDL file located (E5) | Source | `app/database/warehouse.sql` + `app/database/schema.sql:223-281` | Read | **Verified** (was UNVERIFIED) | 9 |
| R-50 Two fact tables with daily grain | Source | `schema.sql:261-281` (`fact_movement_daily` PK = date×warehouse×product; `fact_inventory_daily`) | Read | Verified | 9 |
| R-51 Fact/dim volumes | DB query | `fact_movement_daily` 24,081 · `fact_inventory_daily` 3,000 · `dim_product` 100 · `dim_supplier` 36 | Executed | Verified | 9, 17 |

## Slides 10–15 — Module demo screenshots and workflow

| Claim | Evidence source | Location (file:line / route / test) | Verification | Status | Slide |
|---|---|---|---|---|---|
| R-52 Eight modules each marked "Implemented" | Source + prior analysis | Route groups exist for all eight (R-19, R-45); implemented list `docs/project-analysis/Project_Analysis.md:133-170` | Read | Partially verified — card text must not claim per-module blueprints | 10 |
| R-53 EOQ / reorder module exists | Source + screenshot | `app/routes/ai.py:9` blueprint `/ai`; `/ai/eoq/sensitivity`; `screenshots/18-eoq.png` | Read + opened | Verified | 10 |
| R-54 "AI features beyond EOQ" classification | Slide plan | `slide-plan.md:347` (Claims to Exclude #4) | Read | Verified as a hard exclusion — no ML model in `requirements.txt` | 10, 18 |
| R-55 Dark-default theme with persistent toggle | Source | `app/templates/base.html:21` `localStorage... \|\| 'dark'` fallback; `:36` toggle writes `dark`/`light` | Read | Verified (source default is dark; **captured screenshots are light theme** — see inventory) | 11 |
| R-56 Login-gated with visible role | Screenshot + HTTP | `screenshots/02-dashboard.png` shows `admin / Admin` badge; authenticated `GET /` HTML contains `<div class="user-role">Admin</div>` (`research/kpi-http-check.txt`) | Opened + HTTP fetch | Verified | 11 |
| R-57 Session-only login, no persistent remember cookie | Source | `app/routes/auth.py:38-40` ("No remember cookie"); no `remember=` in `AuthService.authenticate` | Read | Verified | 11 |
| R-58 Chart.js widgets render live seeded data | Screenshot + HTTP | `02-dashboard.png`: Inventory Value 760,314 · Reorder Risk 19 · Stock Health 81%; authenticated `GET /` returns the same strings (`research/kpi-http-check.txt`) | Opened + HTTP fetch | Verified as displayed (see R-60 for the 19-vs-20 conflict) | 11 |
| R-59 Product CRUD via `sp_product_list` and siblings | Source | `procedures.sql` product functions; `screenshots/05-product-form.png` | Read + opened | Verified | 12 |
| R-60 "Reorder point flags 20 below-ROP SKUs" | DB query vs UI | `SELECT COUNT(*) FROM products WHERE current_stock < reorder_point` = **20**; dashboard/reorder UI displays **19** | Executed + screenshot | **Partially verified — UI shows 19**; state the query value and note the UI delta or use 19 with the screenshot | 12, 17 |
| R-61 Below-ROP surfaced on a reorder page | Screenshot + HTTP | `08-reorder-alerts.png` = `/replenishment/alerts` → H1 "Reorder Alerts" (Deficit/Suggested columns); `09-procurement-queue.png` = `/reorder-alerts` → H1 "Procurement Queue" ("below their reorder", "MARK ORDERED") — both string sets confirmed by authenticated fetch (`research/kpi-http-check.txt`, `research/route-h1-check.txt`) | Opened + HTTP fetch | Verified | 12 |
| R-62 Product edits fire audit triggers | Source | `trg_product_audit` in `triggers.sql` | Read | Verified | 12 |
| R-63 Supplier master + SCD2 history | Source + DB | `dim_supplier_scd` = 161 rows (`warehouse.sql`) | Query | Verified (note R-14 nuance) | 13 |
| R-64 PO status transitions via `sp_po_update_status` | Source | `procedures.sql` (`sp_po_update_status`) | Read | Verified | 13 |
| R-65 "87 POs" | DB query | `SELECT COUNT(*) FROM purchase_orders` = **88** (draft 16, approved 18, in_transit 16, received 38); UI Total POs 88 | Executed + screenshot | **Unverified — actual 88**; correct the number | 13, 17 |
| R-66 38 goods receipts | DB query | `SELECT COUNT(*) FROM goods_receipts` = **38** | Executed | Verified | 13 |
| R-67 "Procurement queue groups open purchasing work" | Route + screenshot | `GET /reorder-alerts` renders H1 **"Procurement Queue"** (`research/route-h1-check.txt`); `screenshots/09-procurement-queue.png` captured from that route | HTTP check + opened | Verified (distinct from `08` = `/replenishment/alerts` → "Reorder Alerts"; pairwise pixel diff ≥12) | 13 |
| R-68 Movement form posts to `sp_movement_create` | Source + screenshot | `procedures.sql`; `screenshots/11-movement-form.png` | Read + opened | Verified | 14 |
| R-69 24,425 movements across IN/OUT/adjustment types | DB query | count + type breakdown (R-15) | Executed | Verified | 14 |
| R-70 OUT movement value ≈ ₹2.31 Cr | DB query | `SELECT SUM(m.quantity * p.unit_price) FROM movements m JOIN products p … WHERE type='OUT'` = **23,139,686.08** (≈ ₹2.31 Cr) | Executed | Verified | 14 |
| R-71 Audit trigger records actor and timestamp | Source | `trg_movement_audit` / `trg_audit_*` in `triggers.sql`; `tests/test_audit_attribution.py` | Read + suite | Verified | 14 |
| R-72 Workflow: route → procedure → trigger → ETL → report | Source | `ui.py` handlers, `etl.py`, report queries at `ui.py:1666+` | Read | Verified | 15 |
| R-73 Tests cover each workflow handoff | Test suite | 86 `test_*.py` files under `tests/` (e.g. `test_etl.py`, `test_rbac_hierarchy.py`, `test_movement_ledger_e2e.py`) | Directory listing + suite | Verified | 15 |

## Slides 16–20 — Testing, results, limitations, conclusion

| Claim | Evidence source | Location (file:line / route / test) | Verification | Status | Slide |
|---|---|---|---|---|---|
| R-74 "847 passed, 1 skipped" | Executed test run | run 1: `18 failed, 828 passed, 1 skipped, 1 error` (601.53 s); run 2 (clean): **`1 failed, 846 passed, 1 skipped`** (546.89 s); 848 tests collected both runs | Two full runs + isolated failure re-run | **Unverified — use 846 passed / 1 failed / 1 skipped (848 collected)** | 1, 16, 17, 19 |
| R-75 The one clean-run failure | Executed test run | `tests/test_batch3_phase3.py:92` `test_verify_integrity_reports_intact_chain` — `broken_links == 1` (audit chain) | Read traceback in `research/pytest-run-2.txt` | Verified (real, reproducible failure) | 16 |
| R-76 Run-1 failures were ETL lock-contention | Executed test run | 17/18 run-1 failures were `etl_database(force=True)` returning `skipped: True` on advisory lock 774001; isolated re-run → `17 failed, 9 passed` (`research/pytest-rerun-failed.txt`) | Read | Verified as diagnosed (not counted as passing) | 16 |
| R-77 The skipped test is named | Executed test run | `SKIPPED [1] tests\test_po_receive_p0.py:352 — test DB already contains goods receipts from other tests` | `-rs` flag output | **Verified** (was "name it if asked") | 16, 20 |
| R-78 Test categories: auth, RBAC, API, security, services, caching, ETL | Test files | `test_auth.py`, `test_rbac_hierarchy.py`, `test_api.py`, `test_security.py`, `test_services.py`, `test_cache.py`, `test_etl.py`, `test_etl_failure_handling*.py` | Directory listing | Verified | 16 |
| R-79 "Report fact-table endpoints tested (`tests/test_reports_fact.py`)" | File check | `tests/test_reports_fact.py` **does not exist** in `tests/` (87 entries, no such file) | `Test-Path` = False | **Unverified — remove or rename the citation**; report coverage lives in `test_analytics_pages.py` / `test_batch3_*` | 16 |
| R-80 Dedicated `inventory_db_test` isolation | Source | `tests/conftest.py:42-60` forces `DB_NAME=inventory_db_test`, refuses non-`_test` names, clears `DATABASE_URL` and libpq host overrides | Read | Verified | 16 |
| R-81 20 live screenshots exist | Files | `presentation-workspace/04-evidence/screenshots/01…20` — 20 PNGs, all 1600×900, 91–952 KB, captured 2026-12-14 16:22–16:24 by `capture_screenshots.py` (read-only, admin session, light theme forced) | Directory listing + manifest + pixel analysis | Verified — **1 mislabel (04)**, see `screenshot-inventory.md` | 17 |
| R-81b Each screenshot matches its intended route | Route check + pixels | Authenticated H1 per route recorded in `research/route-h1-check.txt`; active tab of 12–17 measured from tab-pill luminance (165 vs 237 bg) | HTTP + PIL analysis | Verified — all 20 align except `04` (`/products/1` → 302 to `/inventory`) | 10–14, 17 |
| R-82 Seeded volumes 100 / 36 / 10 | DB query | R-11, R-12, R-13 | Executed | Partially verified (10 vs 13 warehouses) | 17 |
| R-83 "84+ procedures, 8 triggers enforcing integrity" | Source | R-06 (90/82 → holds), R-07 (10 triggers → "8" wrong) | Read | Partially verified — change 8 → 10 | 17 |
| R-84 CSP nonces, rate limits, RBAC verified in code | Source | R-33…R-38, R-09 | Read | Verified **as code/config checks only** — no penetration test performed (Claims-to-Exclude #7) | 17 |
| R-85 Reports render from fact tables | Source + screenshots | `ui.py:1666, 1827, 1866`; `12-reports-overview.png`, `17-reports-inventory-health.png` | Read + opened | Verified | 17 |
| R-86 No horizontal scaling / demo deployment | Source | `run.py` (gunicorn single worker config per prior audit `Evidence_Register.md:27`); no orchestration files | Read | Verified (as an absence-of-evidence limitation) | 18 |
| R-87 ETL is single-node thread / job queue, not distributed | Source | `etl.py` thread + advisory lock; `app/worker.py` in-process queue | Read | Verified | 18 |
| R-88 EOQ assumes constant demand; no ML forecasting | Source | EOQ formulas in `app/` services; no ML library in `requirements.txt` | Read | Verified | 18 |
| R-89 "Future: alerting beyond email/Slack" must be reclassified (E20) | Source | `app/services/alert_notifier.py` implements **email** (`Mailer.send_alert`), **Slack** (`SLACK_WEBHOOK_URL`), **webhook** (`ALERT_WEBHOOK_URL`) | Read | **Verified as IMPLEMENTED — move from future scope to current capability** | 18 |
| R-90 Future items (mobile client, supplier portal) | Source | No mobile app or portal routes exist | Read (negative search) | Verified as genuinely absent → correctly "future" | 18 |
| R-91 All six objectives demonstrated | Source + screenshots | Objectives in `docs/project-analysis/Project_Analysis.md:89-101`; screenshots 01–20 | Read + opened | Partially verified — objective #6 (monitoring) is visible only as a page header (`20-monitoring.png`), ETL status section below the fold | 19 |
| R-92 "Evidence register documents every claim" | This file | `presentation-workspace/04-evidence/evidence-register.md` | Written | Verified | 19 |
| R-93 Slide 20 needs no evidence | Slide plan | `slide-plan.md:254-260` | Read | Verified (N/A) | 20 |

---

## Summary of status

- **Total rows:** 94 (R-01 … R-93 incl. R-81b), covering Slides 1–20
- **Verified:** 74 rows
- **Partially verified:** 14 rows — R-04, R-07, R-10, R-13, R-14, R-18, R-28, R-44, R-48, R-52, R-60, R-82, R-83, R-91
- **Unverified / contradicted:** 6 rows — R-03, R-17, R-45, R-65, R-74, R-79
- **Supporting raw evidence:** `research/pytest-run.txt`, `research/pytest-run-2.txt`, `research/pytest-rerun-failed.txt`,
  `research/route-h1-check.txt`, `research/kpi-http-check.txt` (authenticated live KPI/string checks, 2026-12-14)

### Claims that MUST change before the deck is built
1. **Test counts** (Slides 1, 16, 17, 19): 847 passed → **846 passed, 1 failed, 1 skipped (848 collected)**; name the skipped test (`test_po_receive_p0.py:352`).
2. **Triggers** (Slides 2, 6, 17): 8 → **10**.
3. **Purchase orders** (Slides 13, 17): 87 → **88**.
4. **Below-ROP** (Slide 12): query says 20, UI shows 19 — pick one and disclose the delta.
5. **Warehouses** (Slides 2, 11, 17): say "10 active" (master table has 13 rows).
6. **`dim_product`** (Slide 9): drop the "`name` column" half of the caution.
7. **Alert routing** (Slide 18): email/Slack/webhook are **implemented** — move out of "future".
8. **`tests/test_reports_fact.py`** (Slide 16): file does not exist — remove the citation.
9. **Slide 10 blueprint wording**: modules are route groups inside `ui.py`, not separate blueprints.
10. **`01-analysis/project-analysis.md`** does not exist — repoint Slides 3/4/10/18 to `docs/project-analysis/Project_Analysis.md`.
11. **Screenshot `04-inventory-detail.png`** is mislabeled (shows Inventory Ledger + "Product not found" toast; route `/products/1` does not exist) — do not use it as a product-detail visual (see `screenshot-inventory.md`).
