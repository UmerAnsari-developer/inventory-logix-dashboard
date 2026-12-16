# InventoryLogix Module Analysis

**Status key:** Implemented · Partially Implemented · Planned-Not Implemented · Unable to Verify

## 1. Public and authentication module

**Status: Implemented**

- Public landing is served at `/` when unauthenticated; authenticated users receive the dashboard (`app/routes/ui.py:61-65`).
- Login, registration, password reset, username/email availability checks, and logout are registered under `/auth` (`app/routes/auth.py:16-199`).
- Registration always creates a viewer (`app/routes/auth.py:72`; `app/services/auth_service.py:61-83`).
- Login uses bcrypt verification, a database session token, and a browser-session cookie without persistent remember-me behavior (`app/routes/auth.py:38-45`; `app/services/auth_service.py:196-308`).
- Lockout threshold is five failures for 15 minutes, with a PostgreSQL-backed gate (`app/services/auth_service.py:24-29,92-174`).
- Password reset uses a hashed, expiring, single-use token and can revoke live sessions (`app/routes/auth.py:81-164`; `app/services/auth_service.py:310-388`).

**Verification:** authenticated route checks and dashboard badge strings in `presentation-workspace/04-evidence/research/kpi-http-check.txt:1,13`; live HTTP CSRF observation in `route-h1-check.txt:28`.

## 2. Main dashboard module

**Status: Implemented**

The dashboard computes inventory value, actionable reorder count, critical/warning split, units moved today, prior-period deltas, movement series, category mix, low-stock queue, slow movers, top demand/sales, supplier spend, warehouse profile, turnover, and ABC-style value concentration (`app/routes/ui.py:70-383`). The result is cached by date (`app/routes/ui.py:70-74`).

The separate `DashboardService` calls `sp_dashboard_snapshot()`, but no current route imports that service; the registered admin dashboard uses `AdminDashboardService` (`app/services/dashboard_service.py:7-15`; `app/routes/admin/dashboard_routes.py:14-28`). Do not claim the snapshot procedure powers the main dashboard.

**Screenshot:** `02-dashboard.png`.

## 3. Inventory ledger and product module

**Status: Implemented**

- Inventory supports search, category, warehouse, stock-status filters, pagination, status labels, EOQ decoration, and CSV export (`app/routes/ui.py:386-436`; `app/services/product_service.py:14-39`; `app/repositories/product_repo.py:47-56`).
- Product create/edit/delete/detail are registered (`app/routes/ui.py:439-513`).
- Product validation normalizes SKU, validates name/price/warehouse/reorder point, requires the EOQ trio as a group, and rejects direct stock updates (`app/services/product_service.py:42-86`).
- Product repository operations use stored procedures (`app/repositories/product_repo.py:59-108`).
- Audit is captured by the product trigger (`app/database/triggers.sql:177-212`).

**Screenshots:** `03-inventory-ledger.png`, `05-product-form.png`. Do not use `04-inventory-detail.png` as a detail view.

## 4. Movement ledger and stock-control module

**Status: Implemented**

- Record form at `/movements/new`; list/filter/sort/paginate/export at `/movements` (`app/routes/ui.py:632-817`).
- API record/list/product-history/export endpoints also exist (`app/routes/api.py:292-524`).
- Allowed types are IN, OUT, ADJUSTMENT, and RETURN; quantity must be positive (`app/services/movement_service.py:27-39`).
- The Python balance check provides friendly errors, while `sp_movement_record` is the authoritative transactional guard (`app/services/movement_service.py:45-72`; `app/database/procedures.sql:227-270`).
- The movement trigger rejects invalid product IDs and negative stock outcomes (`app/database/triggers.sql:243-270`).

**Screenshot:** `10-movements.png` (inset), `11-movement-form.png` (primary).

## 5. Supplier module

**Status: Partially Implemented**

- Directory listing, find, create, and delete are implemented (`app/routes/ui.py:820-856`; `app/routes/api.py:236-266`).
- Service and repository contain update operations (`app/services/supplier_service.py:48-50`; `app/repositories/supplier_repo.py:46-58`), but no current UI/API route invokes them.
- Supplier analytics calculate spend, reliability, lead time, at-risk suppliers, coverage, PO history, and on-time percentage (`app/routes/ui.py:868-1028`).

**Safe claim:** “The current UI supports supplier listing, creation, and deletion, plus supplier analytics; supplier editing is not exposed.”

**Screenshot:** `06-suppliers.png`.

## 6. Replenishment and EOQ module

**Status: Implemented**

- Candidate query: `reorder_point > current_stock + on_order` (`app/repositories/product_repo.py:145-200`).
- Deficit and suggested quantity use EOQ, optional safety factor, and supplier lead days (`app/services/replenishment_service.py:29-86`).
- Alerts support filters, pagination, sorting, CSV export, AJAX data, product detail, and draft-PO creation (`app/routes/ui.py:3311-3510`).
- `/replenishment/draft-po` creates a draft without changing `on_order` (`app/services/replenishment_service.py:89-159`).

**Screenshot:** `08-reorder-alerts.png`.

## 7. Procurement queue and auto-draft module

**Status: Partially Implemented**

- `/reorder-alerts` presents a procurement queue and supports per-product “mark ordered” plus auto-draft creation (`app/routes/ui.py:516-629`).
- Both older paths create a **draft** PO and immediately call `sp_product_set_on_order` (`app/routes/ui.py:567-574,612-619`).
- The PO function contract says draft POs contribute to `on_order` only when approved (`app/database/procedures.sql:675-699`).

**Safe claim:** “Automated draft-PO generation exists.”  
**Required caveat:** “The older auto-draft path appears to update `on_order` before approval, unlike the documented PO contract; this should be validated before claiming automated procurement is fully correct.”

**Screenshot:** `09-procurement-queue.png`.

## 8. Purchase-order and goods-receipt module

**Status: Implemented**

- Board, supplier/product selection, create, status transition, and receive routes are registered (`app/routes/ui.py:1031-1210`).
- `POService` validates required fields, statuses, quantities, users, in-transit state, and outstanding quantity (`app/services/po_service.py:14-126`).
- `sp_po_transition` locks the PO and applies state, stock, `on_order`, receipt, and movement changes atomically (`app/database/procedures.sql:686-810`).
- Goods receipts are persisted with a unique optional idempotency key (`app/database/schema.sql:162-180`).

**Screenshot:** `07-purchase-orders.png`.

## 9. Warehouse module

**Status: Partially Implemented**

- `/warehouses` displays the latest per-warehouse fact snapshot and falls back to operational product aggregation if ETL has not run (`app/routes/ui.py:1416-1468`; `app/repositories/warehouse_repo.py:13-51`).
- No route creates, edits, or deletes warehouses.
- The live snapshot has 13 warehouse-master rows but 10 dimension/assigned locations. Say “10 active/assigned warehouse locations” with the snapshot date if a count is required.

**Screenshot:** `19-warehouses.png`.

## 10. Analytics and reports module

**Status: Implemented**

Current tabs (`app/templates/reports.html:7-17`):

1. Executive Summary;
2. Warehouse Analytics;
3. Supplier Analytics;
4. Procurement Analytics;
5. Sales Performance;
6. Inventory Health.

- Filters cover month, year, warehouse, and category (`app/routes/ui.py:1471-1559`).
- Heavy movement queries join `fact_movement_daily fm` to `dim_product dp` with `fm.product_key = dp.product_key` (`app/routes/ui.py:1664-1665,1825-1826,1864-1865`).
- ETL maps product keys through `products.sku = dim_product.sku` (`app/database/etl.py:224-230,257-260`).
- The complete report context is cached (`app/routes/ui.py:2896-2898`).

**Screenshots:** `12-reports-overview.png`; `13`–`17` are verified tab alternatives.

### 10.1 Separate report submission/review workflow

**Status: Planned-Not Implemented**

Historical Git commit `0e92927` contains `app/routes/reports_workflow.py`, `app/services/report_service.py`, report workflow templates, and tests. In the current working tree these files are deleted and no workflow blueprint is registered in `app/routes/__init__.py` or `app/__init__.py`. Do not conflate this historical workflow with the implemented six-tab analytics page.

## 11. EOQ calculator and sensitivity module

**Status: Implemented**

- UI at `/eoq-calculator` renders a per-product table and charts (`app/routes/ui.py:2901-2906`; `app/templates/eoq_calculator.html`).
- API calculation at `/api/eoq/calculate` returns EOQ, orders/year, and total cost (`app/routes/api.py:541-561`).
- Sensitivity endpoint at `/ai/eoq/sensitivity` evaluates a deterministic grid (`app/routes/ai.py:12-24`; `app/services/eoq_service.py:48-63`).

**Screenshot:** `18-eoq.png`.

**Important wording:** call this “EOQ optimization and sensitivity analysis,” not “machine-learning forecasting” or “predictive AI.”

## 12. Monitoring and ETL module

**Status: Implemented**

- Monitoring shows active sessions, login/signup history, user activity summaries, daily logins, and ETL status (`app/routes/ui.py:2935-3009`).
- Manual ETL is rate-limited and non-blocking (`app/routes/ui.py:3038-3119`).
- The ETL uses an advisory lock and returns `skipped: true` for a concurrent run (`app/database/etl.py:489-502`).
- Optional queue mode enqueues instead of spawning a thread (`app/routes/ui.py:3012-3035`).

**Screenshot:** `20-monitoring.png`; do not caption it as showing ETL output because the ETL status panel is below the captured fold.

## 13. Notification module

**Status: Implemented**

- User list/detail pages are registered (`app/routes/ui.py:3514-3529`).
- API supports list, mark one read, and mark all read (`app/routes/api.py:567-591`).
- Admin notification center supports list, mark one/all read, and delete (`app/routes/admin/nnotification_center_routes.py:13-63`).
- Notification rows include deduplication support (`app/database/schema.sql:353-373`).

## 14. Settings module

**Status: Partially Implemented**

- Per-user appearance, behavior, threshold, and integration flags are validated and persisted (`app/services/settings_service.py:14-115`; `app/routes/api.py:53-76`).
- The UI route is restricted to write roles (`app/routes/ui.py:2909-2918`).
- The Slack Connect button only flips `slack_connected` (`app/templates/settings.html:183-197`); actual delivery uses environment-configured webhook URLs (`app/services/alert_notifier.py:79-95`).

**Safe claim:** “Per-user preferences and alert thresholds are persisted.”  
**Avoid:** “The user can connect Slack from Settings.”

## 15. Help and contact module

| Feature | Status | Evidence |
|---|---|---|
| Help page | Implemented | `app/routes/ui.py:2921-2924`; `app/templates/help.html` |
| Contact support | Partially Implemented | `app/routes/ui.py:2927-2930`; `app/templates/contact.html:11-13` is a `mailto:` link only |

## 16. REST API module

**Status: Implemented for exposed endpoints; Partially Implemented for overall parity**

- Health, settings, live dashboard, product CRUD, supplier list/get/create, PO create, movement record/list/product history/export, EOQ calculation, notification operations, and selected exports are registered (`app/routes/api.py:35-627`).
- Responses use a consistent JSON envelope (`app/utils/__init__.py`; `tests/test_api.py`).
- OpenAPI 3 JSON is exposed at `/api/openapi.json` (`app/routes/openapi.py:111`).
- The API does not provide update/delete/list parity for every entity, so “complete REST API for all modules” would be overstated.

## 17. Administration modules

| Feature | Status | Key evidence |
|---|---|---|
| Admin dashboard | Implemented | `app/routes/admin/dashboard_routes.py:14-45` |
| User management | Implemented | `app/routes/admin/user_management_routes.py:18-234` |
| Activity history | Implemented | `app/routes/admin/user_activity_routes.py:14-84` |
| Activity analytics | Implemented | `app/routes/admin/user_activity_analytics_routes.py:13-43` |
| System configuration overrides | Implemented | `app/routes/admin/system_config_routes.py:16-128` |
| Log viewer | Implemented | `app/routes/admin/log_viewer_routes.py:14-63` |
| Streaming exports | Implemented | `app/routes/admin/export_routes.py:20-91` |
| Backups/restores | Implemented in code; destructive path unverified live | `app/routes/admin/backup_routes.py:16-127`; backup tests |
| Scheduled audit reports | Implemented | `app/routes/admin/audit_report_routes.py:61-312`; `app/services/audit_report_service.py` |
| Audit integrity output | Partially Implemented | `app/routes/admin/audit_report_routes.py:336-339` likely misreads `RealDictRow` |
| Notification center | Implemented | `app/routes/admin/nnotification_center_routes.py:13-63` |

## 18. Future/non-current modules

| Feature | Status | Evidence |
|---|---|---|
| ML demand forecasting | Planned-Not Implemented | `migrations/versions/20261018_drop_forecast_tables.py:1-40`; no current source match |
| Anomaly detection | Planned-Not Implemented | Same removal migration; no current source match |
| Multi-tenancy | Planned-Not Implemented | No tenant ownership in schema/repositories |
| Barcode scanning | Planned-Not Implemented | No current source/template match |
| Native mobile client | Planned-Not Implemented | No mobile project in repository |
| Supplier portal | Planned-Not Implemented | No external-user role or portal route |
| WebSockets/push | Planned-Not Implemented | No WebSocket dependency/configuration/route |
| OAuth login | Planned-Not Implemented | DB support exists, but no authorization/callback route in `app/routes/auth.py` |
| Report submission/review | Planned-Not Implemented | Historical only; current files deleted/unregistered |

These are future-scope candidates, not roadmap commitments.
