# InventoryLogix Analysis Risks and Gaps

**Verified:** 2026-12-14 against `fb921bc` plus the existing working tree  
**Purpose:** prevent the presentation from overstating implementation, test status, data provenance, or operational readiness

> Severity describes impact on evidence confidence or core behavior, not a penetration-test rating. A **High** item should be disclosed on a limitations or validation slide. A **Medium** item requires careful wording. A **Low** item is mainly a maintainability or evidence-hygiene concern.

## 1. Priority summary

| Priority | Finding | Current status | Presentation impact |
|---|---|---|---|
| High | Best recorded suite is not green: 846 passed, 1 failed, 1 skipped (848 collected) | Confirmed | Must not say “all tests passed” or “847 passed” |
| High | Audit-integrity response unpacks a `RealDictRow` as a tuple | Source-level defect; likely wrong output values | Do not claim the endpoint proves an intact chain |
| High | Older auto-draft paths update `on_order` for a draft PO, conflicting with the PO contract | Confirmed source inconsistency | Describe auto-draft as present but not proven correct end-to-end |
| High | Health failure branch references undefined `LOGGER` | Confirmed source-level defect | Claim only the verified healthy path; do not claim failure-path resilience |
| High | Full current-tree test rerun was not clean and reproducible | Verification gap | Call the retained result “best recorded run,” not a fresh certification |
| Medium | Supplier editing and warehouse CRUD are not exposed | Confirmed | Supplier and warehouse modules are partial, not full operational CRUD |
| Medium | Current report submission/review workflow is historical and unregistered | Confirmed | Do not confuse `/reports` analytics with submission/review workflow |
| Medium | Slack Connect stores a user flag; real routing is environment-configured | Confirmed | Do not say the user can connect Slack from Settings |
| Medium | External alert delivery, destructive restore, and production controls were not exercised live | Verification gap | Code paths exist; live delivery/readiness is unverified |
| Medium | Mutable seeded data makes screenshot and query totals differ | Confirmed | Date every count or omit it |
| Medium | Runtime and documentation contain stale procedure names, trigger counts, ML claims, and report descriptions | Confirmed | Current source supersedes stale documentation |
| Medium | Contact support is a `mailto:` page, not a ticket workflow | Confirmed | Do not claim a support-ticket system |
| Medium | Deployment is single-worker and cloud deployment was not verified | Confirmed | Do not claim horizontal scalability or production availability |
| Low | Requirements use lower bounds rather than exact pins | Confirmed | Do not call the dependency set fully reproducible |
| Low | DataCo source CSV is absent; exact seed provenance/row count cannot be inspected | Confirmed | Say “DataCo-derived seed with synthetic fallback,” not a fixed imported row volume |
| Low | Existing screenshots use forced light theme; screenshot 04 is invalid for product detail | Confirmed | Caption theme correctly and do not use screenshot 04 as product detail |

## 2. High-priority findings

### 2.1 Test suite is not fully green

**Evidence**

- `presentation-workspace/04-evidence/research/pytest-run-2.txt` ends with: `1 failed, 846 passed, 1 skipped, 5 warnings in 546.89s`.
- Failure: `tests/test_batch3_phase3.py:86-92`, `test_verify_integrity_reports_intact_chain`; expected `broken_links == 0`, observed `1`.
- Skip: `tests/test_po_receive_p0.py:352`, because the test database already contained goods receipts from other tests.
- Later attempts also showed ETL advisory-lock contention and residual deleted-test rows; no clean isolated current-tree rerun was obtained.

**Safe wording**

> “The best recorded full run collected 848 tests: 846 passed, 1 failed, and 1 skipped. The remaining failure is in audit-chain integrity verification.”

**Do not claim**

- “847 tests passed,” “847 passed / 1 skipped,” “all 848 passed,” or “fully tested with zero failures.”
- That the skipped goods-receipt test passed.

**Verification needed**

Run once against a fresh dedicated local `*_test` database with no concurrent pytest process, retain the complete output, and distinguish the audit-chain failure from environment/order-dependent failures.

### 2.2 Audit-integrity endpoint likely misreads its database row

**Evidence**

- The application cursor uses `RealDictCursor` (`app/database/connection.py:67-89`).
- `verify_audit_integrity()` executes `SELECT * FROM sp_audit_verify_integrity(%s)` and then does `checked, broken, bad_rows, first_broken_id = row` (`app/routes/admin/audit_report_routes.py:315-348`).
- The comment claims compatibility with both `RealDictRow` and tuple cursors, but unpacking a `RealDictRow` iterates dictionary keys, not the four expected values.

**Likely impact**

The endpoint can return HTTP 200 while placing the wrong objects/values into `rows_checked`, `broken_links`, `bad_hashes`, and `first_broken_id`. The integrity procedure itself is separate from this mapping bug.

**Safe wording**

> “Audit hash-chain verification is implemented in PostgreSQL, and an automated test currently exposes a failure in the intact-chain scenario.”

**Do not claim**

- “The UI proves the audit chain is intact.”
- “Audit integrity verification is fully working.”

**Verification needed**

Return the function as a mapping or access named keys, then assert exact key-to-value mapping in a focused route test.

### 2.3 Draft-PO `on_order` semantics conflict

**Evidence**

- `sp_po_create` adds quantity to `products.on_order` only when a PO is born `approved` or `in_transit`; its contract says draft POs count only after transition to approved (`app/database/procedures.sql:664-699`).
- The older `/reorder-alerts/auto-draft` and `/reorder-alerts/<id>/mark-ordered` paths create a **draft** PO and immediately call `sp_product_set_on_order` (`app/routes/ui.py:531-629`, especially `:567-574` and `:612-619`).
- The newer replenishment draft path explicitly does not change `on_order` (`app/services/replenishment_service.py:89-159`).

**Likely impact**

Draft POs can be counted as on order before approval and may be counted again when approved. That can suppress reorder candidates or overstate committed supply.

**Safe wording**

> “Automated draft-PO generation exists. Two older procurement-queue paths appear to update on-order quantity before approval, so that automation requires business-rule validation before being presented as fully correct.”

**Do not claim**

- “Automated procurement is fully reliable,” “duplicate-free,” or “on-order quantities are always accurate.”

**Verification needed**

Add a focused state-transition test covering draft creation → approval → receipt and compare `products.on_order` against the sum of open approved/in-transit PO quantities.

### 2.4 Health endpoint failure branch references an undefined logger

**Evidence**

- The health route catches a database exception and calls `LOGGER.warning(...)` (`app/routes/api.py:35-49`).
- `LOGGER` is not defined or imported in `app/routes/api.py`; the only occurrence is that call.
- The healthy path was verified separately with HTTP 200 and `database: connected`.

**Likely impact**

When the database check fails, the handler can raise `NameError` before returning its intended safe 503 response. This is a source-level finding, not an observed production outage.

**Safe wording**

> “The anonymous health endpoint was verified healthy against PostgreSQL.”

**Do not claim**

- “The health endpoint safely handles all database failures.”
- “The failure path was exercised.”

**Verification needed**

Use `current_app.logger` or a module logger and add a mocked database-failure test asserting a generic 503 response without a traceback or connection details.

### 2.5 Verification environment is not isolated enough for a clean certification run

**Evidence**

- The test harness correctly forces local PostgreSQL and a `*_test` database (`tests/conftest.py:27-81`).
- During analysis, another pytest process remained active and residual database state affected later attempts.
- Run artifacts include ETL lock-contention failures and residual `TEST_DELETED` data.

**Impact**

A later full run may fail for reasons unrelated to the current implementation, making a raw pass/fail count dependent on execution order and database history.

**Safe wording**

> “Testing was executed against a dedicated local test database, with the retained full-run result and known audit-chain failure.”

**Verification needed**

Use a newly created local test database, stop all other pytest/ETL processes, run once, and preserve the command, environment versions, migration state, and complete output.

## 3. Medium-priority implementation and evidence gaps

### 3.1 Supplier management is partial

- List, find, create, and delete routes exist; service/repository update code exists, but no current route exposes supplier editing (`app/routes/ui.py:820-856`; `app/services/supplier_service.py:12-58`).
- **Safe:** “Supplier listing, creation, deletion, and analytics are implemented.”
- **Avoid:** “Complete supplier CRUD.”

### 3.2 Warehouse administration is partial

- `/warehouses` is a read-only analytics view sourced from warehouse dimensions/facts with an operational-table fallback (`app/routes/ui.py:1416-1468`).
- No warehouse create/edit/delete route is registered.
- The live snapshot had 13 warehouse-master rows but 10 dimension/assigned locations. “10 warehouses” is only safe when qualified as active/assigned/dimension locations and dated.
- **Safe:** “Warehouse analytics are implemented.”
- **Avoid:** “Warehouse administration supports complete CRUD.”

### 3.3 Report submission/review is historical, not current

- Historical commit `0e92927` contains report workflow files.
- In the current working tree, the route/service/templates/tests are deleted or unregistered; the current `/reports` page is a six-tab analytics page.
- **Safe:** “The current reports module provides six analytics tabs.”
- **Avoid:** “Teams can submit and review reports” unless the historical workflow is restored and registered.

### 3.4 External integration semantics are narrower than the UI wording

- Alert-notifier code supports email, Slack incoming-webhook, and generic-webhook routing, but destinations come from environment variables (`app/services/alert_notifier.py:1-98`; `app/config/settings.py:85-89`).
- The Slack Connect button only flips the per-user `slack_connected` flag (`app/templates/settings.html:183-197`); it does not collect or configure a webhook.
- Live external delivery was not exercised.
- **Safe:** “Per-user preferences are persisted, and environment-configured best-effort alert routing code exists.”
- **Avoid:** “Users can connect Slack from Settings” or “external alerts were delivered successfully.”

### 3.5 Contact support is not a workflow

- `/contact` renders a `mailto:` link and guidance; it does not submit or track a support ticket (`app/routes/ui.py:2927-2930`; `app/templates/contact.html:6-13`).
- The visible address and `mailto:` target also differ, which may confuse users.
- **Safe:** “A contact page provides an email link.”
- **Avoid:** “Integrated support-ticket system.”

### 3.6 API coverage is not full UI parity

- The JSON API exposes health, settings, live dashboard, product CRUD, supplier list/get/create, PO creation, movement operations, EOQ, notifications, and selected exports (`app/routes/api.py:35-627`).
- It does not expose equivalent update/delete/list operations for every UI entity.
- **Safe:** “The exposed REST API uses a consistent JSON envelope and covers core product, movement, supplier, PO, EOQ, dashboard, and notification operations.”
- **Avoid:** “Complete REST API for every module.”

### 3.7 Production and recovery behavior is code-reviewed, not operationally certified

- Render configuration exists for a Python service, managed PostgreSQL, one Gunicorn worker/two threads, and a health check (`render.yaml:18-49`; `run.py:41-80`).
- No deployed cloud URL, production health check, migration upgrade, restore rehearsal, RPO/RTO result, or secret-rotation check was available.
- Destructive backup restore was not executed against the live development database.
- **Safe:** “A Render deployment configuration is included.”
- **Avoid:** “Production deployed,” “disaster recovery tested,” “high availability,” or “horizontally scalable.”

### 3.8 Data provenance and volume claims are limited

- Documentation says the seed is derived from the DataCo SMART SUPPLY CHAIN dataset with deterministic synthetic fallback (`README.md:20-23`; `app/database/seed.py`; `app/services/dataset_service.py`).
- The source CSV is absent from the repository, so exact imported row volume and provenance cannot be independently checked.
- **Safe:** “The seed supports DataCo-derived data with a deterministic synthetic fallback.”
- **Avoid:** “Exactly 180,000 imported transactions” or “all displayed records came from the real dataset.”

### 3.9 Mutable live totals must be time-qualified

- The later read-only 2026-12-14 snapshot found 101 active products, 24,426 active movements, 89 active POs, 21 strictly below ROP, and 20 actionable below-ROP SKUs.
- Earlier screenshots show 100 products, 24,425 movements, 88 POs, and 19 actionable below-ROP SKUs.
- The operational warehouse master has 13 rows while the dimension/assigned warehouse count is 10.
- **Safe:** “Live database snapshot, 2026-12-14: …” or “At capture time, the screen showed …”.
- **Avoid:** timeless claims such as “the system contains exactly 100 products.”

### 3.10 Current source and documentation disagree

Known stale items include:

- old procedure names `sp_movement_create` / `sp_po_update_status` instead of current `sp_movement_record` / `sp_po_transition`;
- “8 triggers” instead of the current 10 core triggers;
- SCD2 described on live `dim_product`/`dim_supplier` instead of the `dim_*_scd` history tables;
- removed forecasting/anomaly features still described in older analysis documents;
- old report-tab and integration descriptions;
- exact query-count/latency figures not reproducible from current source.

**Rule:** current source, executed behavior, and dated database queries supersede prose documentation for implementation status.

## 4. Lower-priority maintainability and evidence-hygiene gaps

### 4.1 Dependency versions are not fully pinned

- `requirements.txt` specifies lower bounds such as `flask>=3.0` and `psycopg2-binary>=2.9`.
- **Safe:** “The repository declares its runtime dependencies.”
- **Avoid:** “fully reproducible dependency lock” or “exact production dependency set” without a resolved lock artifact.

### 4.2 Data warehouse shares the operational database

- Operational and analytical tables live in the same PostgreSQL deployment.
- This simplifies local setup but does not demonstrate workload isolation, independent backup policy, or independent scaling.
- **Avoid:** “separate analytics data lake/platform” or “isolated production warehouse.”

### 4.3 RLS is hardening, not tenant isolation

- RLS is enabled on public tables with no policies; the Flask application connects as owner and bypasses RLS (`app/database/schema.sql:475-497`).
- **Safe:** “RLS enablement is present as a database hardening measure.”
- **Avoid:** “multi-tenant isolation,” “organization-scoped access,” or “row-level tenant security.”

### 4.4 Soft-deleted movement history requires careful ETL interpretation

- Historical movement facts built before soft-delete support may retain deleted-movement contributions unless a full rebuild occurs (`app/database/etl.py:239-242`).
- The backward inventory walk intentionally does not filter soft-deleted deltas to remain consistent with `products.current_stock` (`app/database/etl.py:293-304`).
- **Avoid:** claiming perfect historical reconciliation between the operational ledger and warehouse facts without a dated reconciliation query.

### 4.5 Screenshot evidence caveats

- All existing captures use forced light theme; source default is dark (`app/templates/base.html:21-24`).
- `04-inventory-detail.png` is invalid as a product-detail image because the captured ID did not exist. The route itself does exist at `app/routes/ui.py:504`.
- `20-monitoring.png` does not show the ETL result panel because that section is below the captured fold.
- Counts embedded in screenshots are capture-time values.

### 4.6 Existing working-tree state complicates reproducibility

- The repository contains broad pre-existing modifications and deletions across application source, templates, tests, and deleted report-workflow files.
- **Rule:** do not reset or clean the tree as part of analysis; record the exact commit plus working-tree state; do not attribute pre-existing changes to this analysis.

## 5. Features that are safe as future scope but not as current implementation

The following have no current implementation evidence and should appear only under limitations/future scope:

- machine-learning demand forecasting;
- anomaly detection;
- multi-tenant organization isolation;
- barcode scanning;
- native Android/iOS client;
- external supplier portal;
- WebSocket or push update channel;
- OAuth login;
- current report submission/review workflow.

The EOQ `/ai` namespace contains a deterministic sensitivity calculation only (`app/routes/ai.py:9-24`). It is not evidence of a general ML subsystem.

## 6. Required slide wording controls

### Approved concise wording

- “PostgreSQL-backed Flask inventory and procurement application with an application-factory architecture.”
- “Stored-procedure-backed CRUD, role-protected writes, audit triggers, CSRF, CSP nonces, rate limits, and idempotency support.”
- “Daily-grain analytical warehouse with SCD2 history in `dim_product_scd`, `dim_supplier_scd`, and `dim_warehouse_scd`.”
- “Incremental ETL with a PostgreSQL advisory-lock concurrency guard.”
- “Six-tab reporting and deterministic EOQ sensitivity analysis.”
- “Best recorded test run: 848 collected; 846 passed, 1 failed, 1 skipped.”

### Prohibited or unsupported wording

- “AI-powered demand forecasting,” “predictive anomaly detection,” or “ML platform.”
- “Real-time WebSocket updates” or “live push notifications.”
- “Complete supplier/warehouse/API CRUD.”
- “All tests pass,” “847 passed,” or “zero vulnerabilities.”
- “Production-ready,” “horizontally scalable,” “containerized,” or “microservices.”
- “User-configured Slack integration” from the Settings screen.
- “Report submission/review is implemented.”
- “Exactly 100 products / 24,425 movements / 88 POs” without a capture/query date.
- Any `.env` content, credential, reset token, webhook URL, API key, or database password.

## 7. Open questions for the orchestrator or project owner

1. Should the deck show the one audit-chain failure prominently, or use a “validation results and known limitations” treatment that names it without implying the whole application failed?
2. Should the auto-draft `on_order` inconsistency be presented only as a limitation, or should the project owner treat it as a pre-presentation defect to fix and retest?
3. Can a fresh, isolated `inventory_db_test` run be performed before the final deck is locked? This would materially improve the testing slide.
4. Is the DataCo CSV available outside the repository? If not, the deck should omit imported-transaction volume.
5. Should a current product-detail screenshot be recaptured using a real product ID, and should new screenshots use the source-default dark theme?
6. Is a deployed Render URL available for a health check? If not, deployment must remain “configured, not verified.”
7. Do maintainers want the historical report submission/review workflow restored? It should not be presented as current until code and routes are restored.
8. Can backup/restore and external alert delivery be rehearsed in a disposable environment before production-readiness claims are made?

## 8. Evidence hygiene checklist

Before final QA:

- [ ] Exact test summary matches `pytest-run-2.txt`.
- [ ] Trigger count is 10, not 8.
- [ ] Procedure names are current.
- [ ] SCD2 claims name `dim_*_scd` tables.
- [ ] Below-ROP values state their predicate and snapshot/capture time.
- [ ] Warehouse count states “10 active/assigned/dimension locations” if used.
- [ ] Screenshot 04 is excluded from product-detail use.
- [ ] Monitoring screenshot is not captioned as showing ETL output.
- [ ] Light-theme capture caveat is visible where relevant.
- [ ] No claim depends only on stale README/docs wording.
- [ ] No secret or credential appears in any deck artifact.
