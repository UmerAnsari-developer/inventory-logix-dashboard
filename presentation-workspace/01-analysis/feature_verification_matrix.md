# InventoryLogix Feature Verification Matrix

**Compiled:** 2026-12-14  
**Status key:** Implemented · Partially Implemented · Planned-Not Implemented · Unable to Verify

| Feature | Evidence location | Status | What can safely be claimed |
|---|---|---|---|
| Landing and authentication | `app/routes/ui.py:61-65`; `app/routes/auth.py:16-199` | Implemented | Public landing, login, registration, password reset, and logout are live routes. |
| Viewer/manager/admin role model | `app/security/roles.py:27,106-126`; `app/database/schema.sql:6-18` | Implemented | Viewer is read-only; admin/manager are the write roles. |
| Job-role hierarchy | `app/security/roles.py:8-102`; `app/routes/admin/user_management_routes.py:44-80` | Implemented | Fine-grained job roles and reporting-manager assignment are implemented as authorization/profile data. |
| Account lockout | `app/services/auth_service.py:24-29,92-174` | Implemented | Five failed attempts trigger a 15-minute PostgreSQL-backed lockout. |
| Main dashboard | `app/routes/ui.py:61-383`; live `kpi-http-check.txt:1` | Implemented | Dashboard computes inventory, reorder, movement, supplier, category, and warehouse KPIs from live data. |
| Inventory ledger and filters | `app/routes/ui.py:386-436`; `app/services/product_service.py:14-39` | Implemented | Search/filter/page/export inventory ledger is implemented. |
| Product CRUD | `app/routes/ui.py:439-513`; `app/services/product_service.py:42-111` | Implemented | Product create, edit, soft-delete, and detail views exist. |
| Product-detail screenshot | `presentation-workspace/04-evidence/screenshot-inventory.md:31` | Unable to Verify | `04-inventory-detail.png` is invalid because the captured ID did not exist; recapture with a real product ID if needed. |
| Direct stock editing guard | `app/services/product_service.py:61-68`; `app/database/triggers.sql:243-270` | Implemented | Stock cannot be changed through a product update; movement recording is the authoritative path. |
| Movement recording and ledger | `app/routes/ui.py:632-817`; `app/routes/api.py:292-524` | Implemented | IN/OUT/ADJUSTMENT/RETURN recording, filtering, sorting, pagination, and export are implemented. |
| Negative-stock protection | `app/services/movement_service.py:45-72`; `app/database/procedures.sql:227-270` | Implemented | Database transaction and trigger prevent invalid negative stock outcomes. |
| Supplier management | `app/routes/ui.py:820-856`; `app/services/supplier_service.py:12-58` | Partially Implemented | List/create/delete and analytics are exposed; supplier edit is not exposed by a route. |
| Replenishment alerts and draft PO | `app/routes/ui.py:3311-3482`; `app/services/replenishment_service.py:14-189` | Implemented | Deficit, suggested quantity, filters, CSV, product detail, and draft-PO creation are implemented. |
| Auto-reorder procurement queue | `app/routes/ui.py:531-629`; `app/database/procedures.sql:664-699` | Partially Implemented | Automated draft POs exist, but older paths appear to update `on_order` before approval. |
| Purchase-order lifecycle | `app/routes/ui.py:1031-1210`; `app/database/procedures.sql:686-810` | Implemented | Controlled PO states and atomic stock/on-order effects are implemented. |
| Goods receiving | `app/services/po_service.py:81-126`; `app/database/schema.sql:162-180` | Implemented | Partial/full receipts create receipt and movement rows with idempotency support. |
| Warehouse module | `app/routes/ui.py:1416-1468`; `app/repositories/warehouse_repo.py:13-51` | Partially Implemented | Warehouse analytics are implemented; warehouse CRUD is not. |
| Six-tab reports page | `app/routes/ui.py:1471-2898`; `app/templates/reports.html:7-17` | Implemented | Executive, warehouse, supplier, procurement, sales, and inventory-health analytics are implemented. |
| Fact-based report queries | `app/routes/ui.py:1664-1665,1825-1826,1864-1865` | Implemented | Heavy movement sections read `fact_movement_daily` joined to `dim_product` by product key. |
| Report submission/review workflow | Historical `0e92927`; current deleted/unregistered files | Planned-Not Implemented | Do not claim the current app supports report submission or review. |
| EOQ calculator | `app/routes/ui.py:2901-2906`; `app/services/eoq_service.py:13-72` | Implemented | Deterministic EOQ, orders/year, total cost, and per-product table are implemented. |
| EOQ sensitivity endpoint | `app/routes/ai.py:12-24` | Implemented | `/ai/eoq/sensitivity` evaluates a deterministic 3-axis sensitivity surface. |
| General ML/AI subsystem | `app/routes/ai.py:9-24`; no ML dependency | Planned-Not Implemented | The `/ai` namespace contains EOQ sensitivity only; do not call it an ML platform. |
| Monitoring and session analytics | `app/routes/ui.py:2935-3009` | Implemented | Sessions, login/signup history, activity summaries, and ETL status are implemented. |
| Manual ETL trigger | `app/routes/ui.py:3038-3119` | Implemented | A rate-limited, non-blocking ETL action exists. |
| Incremental ETL | `app/database/etl.py:1-14,233-620` | Implemented | High-water-mark ETL builds daily facts and dimensions with stage checkpoints. |
| ETL concurrency guard | `app/database/etl.py:489-502` | Implemented | PostgreSQL advisory lock 774001 skips concurrent ETL runs. |
| SCD2 history | `app/database/warehouse.sql:9-83`; `app/database/etl_procedures.sql:9-192` | Implemented | SCD2 history is in `dim_product_scd`, `dim_supplier_scd`, and `dim_warehouse_scd`; `dim_user` has validity fields. |
| Optional persistent job queue | `app/worker.py:1-151`; `app/database/schema.sql:447-468` | Implemented | PostgreSQL queue, atomic claims, retries/requeue, in-process or standalone worker. |
| System-alert persistence | `app/database/schema.sql:326-347`; `app/monitoring/alerts.py` | Implemented | ETL/backup/pool alerts persist with deduplication. |
| Email/Slack/webhook alert routing | `app/services/alert_notifier.py:1-98` | Partially Implemented | Code exists and is environment-configured/best-effort; live delivery was not verified. |
| User notifications | `app/routes/ui.py:3514-3529`; `app/routes/api.py:567-591` | Implemented | User notification list/detail/read operations are implemented. |
| Admin notification center | `app/routes/admin/nnotification_center_routes.py:13-63` | Implemented | Admin/manager list, mark-read, and delete operations are implemented. |
| Per-user settings | `app/services/settings_service.py:14-115`; `app/routes/api.py:53-76` | Implemented | Preferences and thresholds are validated and stored per user. |
| Slack Connect UI | `app/templates/settings.html:183-197`; `app/services/alert_notifier.py:79-95` | Partially Implemented | The button stores a user flag; it does not configure a Slack webhook. |
| Help page | `app/routes/ui.py:2921-2924` | Implemented | Authenticated static guidance is available. |
| Contact support | `app/templates/contact.html:11-13` | Partially Implemented | A `mailto:` link exists; no ticket/form/tracking workflow exists. |
| REST API | `app/routes/api.py:35-627` | Implemented | Health, settings, dashboard, products, suppliers, PO create, movements, EOQ, notifications, and selected exports are exposed. |
| Complete API parity | `app/routes/api.py:35-627` | Partially Implemented | API CRUD/listing does not cover every UI entity and operation. |
| OpenAPI document | `app/routes/openapi.py:111`; `tests/test_openapi_contract.py` | Implemented | OpenAPI 3 JSON is exposed at `/api/openapi.json`. |
| Streaming exports | `app/services/export_service.py:18-218`; `tests/test_streaming_exports.py` | Implemented | Inventory, movement, product, supplier, and PO CSV exports stream. |
| Admin dashboard | `app/routes/admin/dashboard_routes.py:14-45` | Implemented | Admin KPIs and health are served by `AdminDashboardService`. |
| Admin user management | `app/routes/admin/user_management_routes.py:18-234` | Implemented | Admin-only create/edit/activate/role-change workflows exist. |
| Activity history and analytics | `app/routes/admin/user_activity_routes.py:14-84`; `app/routes/admin/user_activity_analytics_routes.py:13-43` | Implemented | Filterable history, daily counts, top users/actions, and recent activity exist. |
| System configuration overrides | `app/routes/admin/system_config_routes.py:16-128` | Implemented | Admin-only allowlisted overrides have validation, audit, and masking. |
| Log viewer | `app/routes/admin/log_viewer_routes.py:14-63` | Implemented | Filtered/paginated logs are available with traversal protection. |
| Backup/restore | `app/routes/admin/backup_routes.py:16-127`; backup tests | Implemented | Admin code paths and tests exist; destructive restore was not run on live data. |
| Scheduled audit reports | `app/routes/admin/audit_report_routes.py:61-312`; `app/services/audit_report_service.py` | Implemented | Schedule, generate, run, job status, and due-report processing are present. |
| Audit-integrity endpoint output | `app/routes/admin/audit_report_routes.py:336-339` | Partially Implemented | A `RealDictRow` is unpacked as a tuple, so returned count fields are likely wrong. |
| Stored-procedure persistence | `app/repositories/*`; `app/database/procedures.sql` | Implemented | The current SQL inventory supports the safe claim “84+ stored procedures.” |
| Database triggers | `app/database/triggers.sql:62-368` | Implemented | The current count is 10 core triggers, including movement validation and audit attribution. |
| Database constraints and RLS | `app/database/schema.sql:136-180,475-565` | Implemented | Key/quantity/status constraints and RLS enablement are present. |
| Cache and invalidation | `app/utils/cache.py:23-242` | Implemented | Named TTL/LRU caches and mutation-driven invalidation are implemented. |
| CSRF/CSP/security headers | `app/security/headers.py:9-46`; `app/config/settings.py:31-61` | Implemented | CSRF, per-request CSP nonces, defensive headers, secure cookies, and trusted hosts are configured. |
| Idempotency | `app/utils/idempotency.py:82-182`; `tests/test_idempotency_ui.py` | Implemented | Write keys are reserved, successful responses replayed, and failed reservations released. |
| Automated test suite | `presentation-workspace/04-evidence/research/pytest-run-2.txt` | Partially Implemented | Best recorded run: 848 collected; 846 passed, 1 failed, 1 skipped. The suite is not green. |
| Render deployment configuration | `render.yaml:18-49`; `run.py:41-80` | Implemented | Blueprint, managed PostgreSQL, one-worker Gunicorn, health check, and env wiring exist. |
| Production cloud deployment | No deployed URL evidence | Unable to Verify | Deployment is configured locally but no cloud deployment was verified. |
| Demand forecasting | `migrations/versions/20261018_drop_forecast_tables.py:1-40` | Planned-Not Implemented | The feature was explicitly removed from code/routes/templates/tests. |
| Anomaly detection | Same removal migration; no source match | Planned-Not Implemented | Not a current feature. |
| Multi-tenancy | No tenant ownership in schema/repositories | Planned-Not Implemented | The current model is single-tenant. |
| Barcode scanning | No source/template match | Planned-Not Implemented | SKU is a text field only. |
| Native mobile client | No mobile project | Planned-Not Implemented | Responsive web behavior is not a native client. |
| Supplier portal | No external-user role or portal route | Planned-Not Implemented | Suppliers are managed by internal users only. |
| WebSockets/push | No WebSocket dependency/configuration/route | Planned-Not Implemented | Live API/background work is not push streaming. |
| OAuth login | DB support only; no callback route | Planned-Not Implemented | OAuth login is not exposed in the auth UI/routes. |
| DataCo-derived seed | `README.md:20-23`; `app/database/seed.py`; source CSV absent | Partially Implemented | Seed data exists, but exact source-dataset provenance/row volume cannot be independently inspected from the repository. |

The canonical machine-readable matrix is `presentation-workspace/01-analysis/feature-matrix.json`.
