# InventoryLogix Project Analysis

**Analysis date:** 2026-12-14  
**Repository:** `fb921bc` plus the existing working tree  
**Application:** Flask + PostgreSQL inventory and procurement management system  
**Live verification:** `http://localhost:5000/api/health` returned HTTP 200 with `database: connected` and `status: healthy` on 2026-12-14.

> This is the canonical, evidence-based project analysis for the presentation workflow. Claims are tied to source code, routes/functions, tests, live HTTP evidence, screenshots, or a dated read-only database query. Documentation is secondary where it conflicts with current source.

## 1. Executive summary

InventoryLogix is a runnable, server-rendered Flask application for warehouse inventory, stock movements, suppliers, replenishment, purchase orders, and analytics. It combines an operational PostgreSQL model with a daily-grain analytical warehouse, deterministic EOQ calculations, role-protected CRUD, auditability, caching, CSV exports, ETL, and an optional persistent job queue.

The current application contains **107 application route decorators** (34 UI, 27 API, 7 auth, 1 EOQ/AI, 1 OpenAPI, and 37 admin routes; plus Flask's static route). It is not a collection of static mockups: product, movement, supplier, PO, report, monitoring, and administration paths execute against PostgreSQL. The current `/reports` page has six analytics tabs and reads heavy movement sections from `fact_movement_daily` joined to `dim_product` by `product_key` (`app/routes/ui.py:1664-1665,1825-1826,1864-1865`).

The strongest implementation claims are:

- application-factory architecture with registered blueprints (`app/__init__.py:46-49,286-302`);
- authenticated product, movement, PO, supplier, reports, EOQ, monitoring, export, and admin workflows;
- atomic stock and PO state transitions in PostgreSQL functions (`app/database/procedures.sql:227-270,664-810`);
- ten current core triggers, including movement validation and audit attribution (`app/database/triggers.sql:62-368`);
- incremental ETL with an advisory-lock concurrency guard (`app/database/etl.py:474-522`);
- per-user settings, in-process TTL/LRU caches, idempotent writes, CSRF, CSP nonces, rate limits, and role guards;
- an optional PostgreSQL-backed job queue and worker (`app/worker.py:1-151`);
- a broad pytest suite: **848 collected; 846 passed, 1 failed, 1 skipped** in the best recorded run (`presentation-workspace/04-evidence/research/pytest-run-2.txt`).

Important limitations must remain visible: the suite is not fully green; supplier editing and warehouse CRUD are not exposed; contact support is only a `mailto:` link; the Slack setting does not configure a webhook; some auto-draft PO paths appear to conflict with the database `on_order` contract; and the former report submission/review workflow is historical rather than current. Machine-learning forecasting, anomaly detection, multi-tenancy, barcode scanning, a native mobile client, an external supplier portal, WebSockets, OAuth login, and current report submission/review are not implemented.

## 2. Purpose, domain, and target users

### 2.1 Purpose

The implemented purpose is to centralize inventory and procurement operations:

1. maintain product and supplier master data;
2. record immutable stock movements and update stock atomically;
3. detect products below reorder points and calculate replenishment quantities;
4. manage purchase orders through controlled state transitions and goods receipts;
5. expose operational dashboards, warehouse/supplier/procurement analytics, and EOQ analysis;
6. provide an administrative layer for users, activity, configuration, logs, backups, exports, scheduled reports, and notifications.

This purpose is inferred from the registered routes and services, not from a market claim. Evidence: `app/routes/ui.py:61-3529`, `app/routes/api.py:35-627`, and `app/routes/admin/*`.

### 2.2 Domain

The domain is warehouse inventory and procurement management. Concrete domain entities are users, suppliers, products, movements, purchase orders, goods receipts, warehouses, settings, sessions, audit records, notifications, system alerts, and warehouse facts/dimensions (`app/database/schema.sql:6-468`, `app/database/warehouse.sql:9-167`).

### 2.3 Target users

The code supports these internal roles:

| Role / audience | Verified capability | Evidence |
|---|---|---|
| Viewer | Read-only operational access; self-registration creates this role | `app/services/auth_service.py:61-83`; `app/security/roles.py:27,124-126` |
| Manager | Read/write access to operational data; write guards permit manager | `app/security/roles.py:27,124-126` |
| Admin | Full application and administration access; admin-only user/config/backup screens | `app/routes/admin/user_management_routes.py:18-20`; `app/routes/admin/system_config_routes.py:16-18`; `app/routes/admin/backup_routes.py:16-18` |
| Inventory / procurement / warehouse staff | Job-role permission taxonomy and dashboard modules | `app/security/roles.py:8-102` |
| Reporting manager | Organizational visibility relationship, implemented as user/profile data | `app/security/roles.py:3-6`; `app/services/user_service.py:16-90` |

There is **no external supplier account model** in the current security design (`app/security/roles.py:29-37`).

## 3. Problem statement

The safe problem statement is: **inventory and procurement decisions need a single system of record for stock, reorder risk, supplier context, purchase-order state, and warehouse analytics, while enforcing stock integrity, authorization, and auditability.**

This is supported by the implemented controls:

- direct product stock edits are rejected; stock changes through the movement funnel (`app/services/product_service.py:61-68`, `app/services/movement_service.py:30-106`);
- negative stock and invalid product references are blocked in the database (`app/database/triggers.sql:243-270`);
- PO transitions and their inventory effects are validated atomically (`app/database/procedures.sql:686-810`);
- below-reorder candidates are computed against stock plus quantity already on order (`app/repositories/product_repo.py:145-200`);
- writes are protected by role checks, rate limits, idempotency, and audit records (`app/security/roles.py:106-141`, `app/utils/idempotency.py:82-182`, `app/database/triggers.sql:177-368`).

No claim is made that the project has measured a business cost, production downtime, inventory shrinkage, or financial impact.

## 4. Objectives supported by the implementation

| Objective | Implementation evidence | Safe claim |
|---|---|---|
| Centralize inventory master data | Product/supplier routes, services, repositories, and procedures: `app/routes/ui.py:386-513,820-856`; `app/database/procedures.sql:8-226` | Implemented |
| Preserve stock correctness | Movement validation, row locking/stock-floor procedure, and non-negative constraints: `app/services/movement_service.py:1-106`; `app/database/procedures.sql:227-270`; `app/database/triggers.sql:243-270` | Implemented |
| Support replenishment decisions | Reorder candidate queries, deficit/EOQ logic, alerts, and draft-PO routes: `app/repositories/product_repo.py:145-241`; `app/services/replenishment_service.py:14-189`; `app/routes/ui.py:3311-3482` | Implemented |
| Manage procurement lifecycle | PO board, create/transition/receive routes, state machine, receipt table: `app/routes/ui.py:1031-1210`; `app/database/procedures.sql:664-810` | Implemented |
| Provide decision dashboards | Main dashboard, six-tab reports, supplier/procurement analytics, warehouses: `app/routes/ui.py:61-383,1416-2898` | Implemented |
| Add operational analytics | Incremental ETL, daily facts, SCD2 history, monitoring page: `app/database/etl.py:233-620`; `app/database/warehouse.sql:9-167`; `app/routes/ui.py:2935-3009` | Implemented |
| Protect and audit operations | Auth, lockout, RBAC, CSRF, CSP, audit triggers, idempotency | Implemented |
| Operate administration safely | Users, activity, configuration, logs, backups, exports, scheduled reports, notifications | Implemented as code; destructive/live external paths not exercised in this analysis |

## 5. Scope

### 5.1 In scope and evidenced

- public landing and authentication;
- inventory, product, movement, supplier, replenishment, PO, warehouse, report, EOQ, monitoring, notification, help/contact, and settings pages;
- JSON API for health, settings, live dashboard, product CRUD, supplier reads/create, PO create, movement recording/list/history/export, EOQ, notifications, and selected exports;
- admin dashboard, user management, activity history/analytics, configuration overrides, logs, exports, backups/restores, scheduled audit reports, and notification center;
- operational PostgreSQL schema, stored-procedure-backed repositories, audit triggers, constraints, and RLS enablement;
- daily fact/dimension warehouse, SCD2 history, incremental ETL, monitoring, and optional job queue;
- automated unit, integration, route, security, ETL, and browser-oriented tests.

### 5.2 Explicitly out of current scope

The following are **not implemented** in the current source:

- demand forecasting and anomaly detection (explicitly removed by `migrations/versions/20261018_drop_forecast_tables.py:1-40`);
- multi-tenant ownership/isolation;
- barcode scanning;
- native Android/iOS client;
- external supplier portal;
- WebSocket or push update channel;
- OAuth login (database columns/functions exist, but no OAuth authorization/callback route);
- current report submission/review workflow.

The EOQ `/ai` namespace is a calculation/sensitivity endpoint, not evidence of a general ML subsystem (`app/routes/ai.py:9-24`).

## 6. System architecture

### 6.1 Layered request path

```text
Browser / HTTP client
        |
        v
Flask application factory (app/__init__.py:46-201)
        |
        +-- auth / UI / API / EOQ / OpenAPI / admin blueprints
        |
        v
Route-level authentication, CSRF, rate limiting, role guards
        |
        v
Service layer: validation and domain orchestration
        |
        v
Repository layer: parameterized SQL calls
        |
        v
PostgreSQL functions / triggers / constraints
        |
        +--> operational tables
        +--> star-schema dimensions and daily facts
        +--> audit, sessions, notifications, monitoring, job queue
```

Evidence: `app/__init__.py:247-302`; `app/routes/api.py:181-220`; `app/services/product_service.py:42-111`; `app/repositories/product_repo.py:43-124`; `app/database/procedures.sql:8-1487`.

### 6.2 Application factory and blueprint registration

`create_app()` initializes configuration, compression, logging, CSRF, rate limiting, Flask-Login, security headers, blueprints, context processors, error handlers, request timing, and admin-session timeout (`app/__init__.py:46-201,247-335`). Fourteen blueprints are registered: auth, UI, API, AI, OpenAPI, and ten admin blueprints (`app/__init__.py:286-302`).

The modules described in the presentation are **route groups**, not one blueprint per module. Products, suppliers, POs, movements, reports, monitoring, and EOQ all live in the single `ui_bp` (`app/routes/ui.py:53`).

### 6.3 Database access pattern

Repositories issue parameterized calls (`%s` placeholders) and mostly invoke `sp_*` functions. Examples:

- products: `sp_product_list`, `sp_product_find`, `sp_product_create`, `sp_product_update`, `sp_product_delete` (`app/repositories/product_repo.py:47-108`);
- movements: `sp_movement_record`, `sp_movement_list`, `sp_movement_count`, `sp_movement_export_data` (`app/repositories/movement_repo.py:39-117`);
- purchase orders: `sp_po_create`, `sp_po_transition`, `sp_goods_receipt_list` (`app/repositories/po_repo.py:25-107`).

The current database SQL inventory is 129 `CREATE FUNCTION` definitions / 121 unique function names, including 92 unique `sp_*` names. `app/database/procedures.sql` alone has 90 definitions / 82 unique names. The presentation-safe lower bound is **84+ stored procedures**.

### 6.4 Background work and deployment profile

- Default ETL from `/monitoring/run-etl` runs in a non-blocking daemon thread with an in-process guard (`app/routes/ui.py:3038-3119`).
- `JOB_QUEUE_ENABLED=1` switches to a persistent PostgreSQL queue; the worker can run in-process or standalone with `python -m app.worker` (`app/config/settings.py:110-114`, `app/worker.py:1-151`).
- Render runs one Gunicorn worker with two threads and uses `/api/health` as the health check (`render.yaml:23-49`, `run.py:41-80`).
- The in-process cache is deliberately aligned to the one-worker deployment (`app/utils/cache.py:1-10`).

## 7. Route and screen inventory

### 7.1 Principal user-facing modules

| Module | Main route(s) | Implemented behavior | Status | Evidence |
|---|---|---|---|---|
| Landing / auth | `/`, `/auth/login`, `/auth/register`, `/auth/forgot-password`, `/auth/reset-password/<token>`, `/auth/logout` | Public landing; authenticated dashboard; registration, reset, logout | Implemented | `app/routes/auth.py:16-199`; `app/routes/ui.py:61-65` |
| Main dashboard | `/` | Inventory value, reorder risk, stock health, movement charts, top demand/sales, suppliers, warehouses | Implemented | `app/routes/ui.py:61-383` |
| Inventory | `/inventory`, `/inventory/export` | Search/filter/page ledger and CSV export | Implemented | `app/routes/ui.py:386-436` |
| Products | `/products/new`, `/products/<id>/edit`, `/products/<id>/delete`, `/products/<id>` | Create/edit/delete/detail | Implemented | `app/routes/ui.py:439-513` |
| Movements | `/movements`, `/movements/new` | Record movements; filter/sort/page ledger and export | Implemented | `app/routes/ui.py:632-817` |
| Suppliers | `/suppliers` | List, create, delete; update service exists but no edit route | Partially Implemented | `app/routes/ui.py:820-856` |
| Replenishment | `/replenishment/alerts`, `/replenishment/dashboard`, `/replenishment/draft-po`, `/replenishment/product/<id>` | Deficit, suggested quantity, filters, CSV, draft PO | Implemented | `app/routes/ui.py:3311-3510` |
| Purchase queue | `/reorder-alerts`, `/reorder-alerts/auto-draft`, `/reorder-alerts/<id>/mark-ordered` | Procurement queue and automated draft creation | Partially Implemented | `app/routes/ui.py:516-629` |
| Purchase orders | `/purchase-orders`, `/purchase-orders/<id>/status`, `/purchase-orders/<id>/receive` | Board, create, transition, receive | Implemented | `app/routes/ui.py:1031-1210` |
| Warehouses | `/warehouses` | Read-only warehouse analytics with fallback | Partially Implemented | `app/routes/ui.py:1416-1468` |
| Reports | `/reports` | Six analytics tabs and filters | Implemented | `app/routes/ui.py:1471-2898`; `app/templates/reports.html:7-17` |
| EOQ | `/eoq-calculator`, `/ai/eoq/sensitivity` | EOQ table, cost curve, sensitivity surface | Implemented | `app/routes/ui.py:2901-2906`; `app/routes/ai.py:12-24` |
| Monitoring | `/monitoring`, `/monitoring/run-etl` | Sessions/login activity and manual ETL | Implemented | `app/routes/ui.py:2935-3119` |
| Notifications | `/notifications`, `/notifications/<id>` | User notification list/detail | Implemented | `app/routes/ui.py:3514-3529` |
| Settings | `/settings`, `/api/settings` | Per-user preferences and thresholds | Implemented | `app/routes/ui.py:2909-2918`; `app/routes/api.py:53-76` |
| Help | `/help` | Static authenticated guidance | Implemented | `app/routes/ui.py:2921-2924` |
| Contact | `/contact` | `mailto:` link only | Partially Implemented | `app/routes/ui.py:2927-2930`; `app/templates/contact.html:11-13` |

### 7.2 Administration modules

| Module | Route prefix | Implemented behavior | Evidence |
|---|---|---|---|
| Admin dashboard | `/admin/dashboard` | Admin KPIs and health | `app/routes/admin/dashboard_routes.py:11-45` |
| User management | `/admin/users` | Admin-only create/edit/toggle/role change | `app/routes/admin/user_management_routes.py:13-234` |
| Activity | `/admin/user_activity` | Filterable activity history | `app/routes/admin/user_activity_routes.py:11-84` |
| Activity analytics | `/admin/user_activity_analytics` | Daily counts, top users/actions, recent activity | `app/routes/admin/user_activity_analytics_routes.py:10-43` |
| System configuration | `/admin/system_config` | Allowlisted overrides with validation/audit | `app/routes/admin/system_config_routes.py:13-128` |
| Logs | `/admin/logs` | Filtered/paginated log viewer | `app/routes/admin/log_viewer_routes.py:11-63` |
| Exports | `/admin/export` | Streaming CSV exports | `app/routes/admin/export_routes.py:11-91` |
| Backups | `/admin/backup` | Admin backup/restore/delete | `app/routes/admin/backup_routes.py:13-127` |
| Audit reports | `/admin/audit_report` | Schedule, generate, run, job status, integrity route | `app/routes/admin/audit_report_routes.py:61-348` |
| Notification center | `/admin/notifications` | List/mark/delete notifications | `app/routes/admin/nnotification_center_routes.py:10-63` |

## 8. Core business rules and calculations

### 8.1 Stock integrity

- Allowed movement types are `IN`, `OUT`, `ADJUSTMENT`, `RETURN` (`app/services/movement_service.py:27-39`).
- Quantity must be positive.
- `OUT` cannot make stock negative; `ADJUSTMENT` cannot result in negative stock.
- The friendly Python check is not authoritative; `sp_movement_record` performs the transactional stock-floor check (`app/services/movement_service.py:45-72`).
- The movement trigger rejects invalid product IDs and negative stock outcomes (`app/database/triggers.sql:243-270`).

### 8.2 Replenishment

- A candidate exists when `reorder_point > current_stock + on_order` (`app/repositories/product_repo.py:153-158`).
- `deficit = max(0, reorder_point - current_stock - on_order)` (`app/services/replenishment_service.py:46-57`).
- Suggested quantity is `max(EOQ, deficit)`; a safety factor can add lead-time demand and the result is rounded to at least one unit (`app/services/replenishment_service.py:59-86`).
- The newer `/replenishment/draft-po` path does **not** change `on_order` while creating a draft (`app/services/replenishment_service.py:89-159`). The older auto-draft and mark-ordered paths **do** call `sp_product_set_on_order` for a draft PO (`app/routes/ui.py:567-574,612-619`). This is inconsistent with the documented PO contract (`app/database/procedures.sql:675-699`) and should be shown as a caveat, not a successful automation guarantee.

### 8.3 Purchase-order state machine

Allowed transitions are:

```text
draft -> approved | cancelled
approved -> in_transit | cancelled
in_transit -> received | cancelled
received / cancelled -> terminal
```

The function locks the PO row, rejects invalid transitions, and applies `on_order`, receipt, movement, and stock effects (`app/database/procedures.sql:686-810`). A partial receipt keeps the PO `in_transit` until the full quantity is received (`app/database/procedures.sql:797-805`).

### 8.4 EOQ

The deterministic calculation uses annual demand, ordering cost, and holding cost. The sensitivity service evaluates a 5-demand × 4-ordering-cost grid for a fixed holding cost (`app/services/eoq_service.py:48-63`). This is not demand forecasting.

### 8.5 Stock status and days of cover

Product rows are decorated with configurable low/critical thresholds, EOQ, stock-status labels, runway/ROP ratios, and days of cover (`app/repositories/product_repo.py:8-40`; `app/utils/helpers.py`).

## 9. Database and data warehouse

### 9.1 Operational model

- `users` → `products` → `movements`; `users` also attributes movements.
- `suppliers` ← `products`; `suppliers` and `products` are required by `purchase_orders`.
- `purchase_orders` → `goods_receipts`.
- `users` → `user_settings`, `user_sessions`, `audit_log`, `notifications`, and admin metadata.

Foreign keys and delete behavior are defined in `app/database/schema.sql:38-180,283-299,353-468`.

### 9.2 Star schema

`dim_date`, `dim_warehouse`, `dim_product`, and `dim_supplier` feed `fact_movement_daily` and `fact_inventory_daily`, each at date × warehouse × product grain (`app/database/schema.sql:217-281`). The enhanced warehouse also defines login, session, signup, and audit facts (`app/database/warehouse.sql:85-167`).

### 9.3 SCD2 nuance

SCD2 history is in:

- `dim_product_scd` (`app/database/warehouse.sql:9-29`);
- `dim_supplier_scd` (`:32-47`);
- `dim_warehouse_scd` (`:51-64`);
- `dim_user` also has `valid_from`, `valid_to`, `is_current`, and `row_hash` (`:68-83`).

The live `dim_product` and `dim_supplier` tables do **not** have validity columns (`app/database/schema.sql:243-259`).

### 9.4 ETL

- dimensions are built from operational data (`app/database/etl.py:133-230`);
- movement facts join `products` to `dim_product` by `sku` and to `dim_warehouse` by warehouse name (`:233-268`);
- inventory facts use a backward stock walk with non-negative clamping (`:271-354`);
- incremental runs use the `etl_state.last_movement_id` watermark (`:507-592`);
- a full rebuild truncates and reconstructs the analytical tables (`:600-620`);
- concurrent runs are serialized by advisory lock 774001 (`:489-502`).

### 9.5 Dated live snapshot

A read-only query executed on **2026-12-14** returned:

| Measure | Snapshot value |
|---|---:|
| Active products | 101 |
| Active suppliers | 36 |
| Active movements | 24,426 |
| Active purchase orders | 89 |
| Goods receipts | 38 |
| Warehouse master rows | 13 |
| `dim_warehouse` rows | 10 |
| Distinct assigned product warehouses | 10 |
| Strictly below ROP | 21 |
| Actionable below ROP (`<= ROP` and `on_order <= 0`) | 20 |
| `fact_movement_daily` rows | 24,081 |
| `fact_inventory_daily` rows | 3,000 |
| `dim_product_scd` rows | 470 |
| `dim_supplier_scd` rows | 161 |
| `dim_warehouse_scd` rows | 151 |
| Movement date range | 2024-01-01 to 2026-12-14 |
| Active OUT movement value | ₹23,139,686.08 |

These are mutable database values. Label them as a dated snapshot; do not present them as immutable project facts. Screenshots captured earlier show slightly smaller totals (for example, 100 products and 88 POs) because the seed is mutable.

## 10. Security, authorization, and auditability

### 10.1 Authentication

- bcrypt password verification and a two-stage database auth flow (`app/services/auth_service.py:196-308`);
- five-attempt / 15-minute lockout using both an in-process gate and PostgreSQL-backed state (`:24-40,92-174`);
- browser-session-only login; no `remember=True` (`app/routes/auth.py:38-45`);
- live session-token validation and revocation after reset/deactivation (`app/__init__.py:260-280`).

### 10.2 Authorization

- coarse role tier: viewer/manager/admin (`app/database/schema.sql:6-18`);
- write role tuple: admin/manager (`app/security/roles.py:27,124-126`);
- job-role permission taxonomy with server-side `permission_required` checks (`app/security/roles.py:46-102,129-141`);
- admin-only screens for users, backups, and system configuration;
- shorter 30-minute sliding admin session timeout (`app/__init__.py:105-144`).

### 10.3 Web protections

- CSRF enabled (`app/config/settings.py:56-57`);
- per-request CSP nonce and security headers (`app/security/headers.py:9-46`);
- route rate limits (login 10/min, register 5/min, API writes 30/min, movements 60/min);
- trusted-host allowlist for reset-link generation (`app/config/settings.py:36-51`);
- body size limit and safe error pages (`app/config/settings.py:59-61`; `app/__init__.py:338-420`).

### 10.4 Audit and consistency

- product, supplier, movement, PO, signup, and session triggers write audit rows (`app/database/triggers.sql:62-368`);
- admin actions use the `audit_admin_action` decorator;
- database constraints prevent negative stock/ROP/cost and invalid movement/PO values (`app/database/schema.sql:136-180,503-574`);
- idempotency reserves a key before write execution and replays successful responses (`app/utils/idempotency.py:82-180`).

No penetration test, external security assessment, or production secret rotation check was performed.

## 11. Performance design

Performance claims must be limited to implemented mechanisms, not unmeasured speed claims.

- Named in-process TTL/LRU caches with per-key build locks and broad mutation invalidation (`app/utils/cache.py:23-211`).
- Current TTLs include products/suppliers/dashboard 300 s, reports 3,600 s, monitoring 60 s, API 120 s, global 600 s, EOQ 600 s, and replenishment alerts 180 s (`app/utils/cache.py:126-137`).
- Dashboard aggregates are batched and the result is cached per date (`app/routes/ui.py:70-74,89-223`).
- Plotly is loaded only by dashboard and EOQ templates; the shared base loads Chart.js, datalabels, GSAP, and ScrollTrigger (`app/templates/base.html:47-51`; `app/templates/dashboard.html:5`; `app/templates/eoq_calculator.html:5`).
- Reports cache heavy analytics and read movement facts from the warehouse (`app/routes/ui.py:1664-1665,1825-1826,1864-1865,2896-2898`).
- CSV exports stream responses (`app/services/export_service.py:18-58`; `app/routes/admin/export_routes.py:14-18`).
- ETL is non-blocking from the UI and protected against concurrent runs (`app/routes/ui.py:3038-3119`; `app/database/etl.py:489-502`).

Do not repeat stale README claims such as a separate 60-second context-processor cache or an exact 14→11 query count. The current code does not clearly evidence those exact statements.

## 12. Testing and validation

### 12.1 Recorded result

The best recorded full run is in `presentation-workspace/04-evidence/research/pytest-run-2.txt`:

```text
1 failed, 846 passed, 1 skipped, 5 warnings in 546.89s (0:09:06)
```

- **Collected:** 848 tests.
- **Failed:** `tests/test_batch3_phase3.py:92`, `test_verify_integrity_reports_intact_chain`; expected `broken_links == 0`, observed `1`.
- **Skipped:** `tests/test_po_receive_p0.py:352`, because the test database already contained goods receipts from other tests.
- The repository currently contains **84 `test_*.py` files**.

The earlier claimed “847 passed / 1 skipped” was not reproduced and must not be used.

### 12.2 Coverage themes

Files demonstrate coverage for authentication and lockout (`test_auth.py`, `test_auth_lockout.py`, `test_password_reset_flow.py`), RBAC (`test_roles.py`, `test_rbac_hierarchy.py`), API envelope/CRUD (`test_api.py`, `test_openapi_contract.py`), security/headers (`test_security.py`, `test_admin_csrf.py`, `test_admin_rate_limits.py`), services (`test_services.py`, `test_po_service.py`, `test_movement_ledger_service.py`), caching (`test_cache.py`), ETL (`test_etl.py`, `test_etl_failure_handling*.py`), reports (`test_analytics_pages.py`), idempotency (`test_idempotency_ui.py`), streaming exports (`test_streaming_exports.py`), backup/encryption, queue worker, and UI/static accessibility.

### 12.3 Verification caveat

A clean current-tree full rerun was not obtained because another pytest process remained active and residual test-database state affected later attempts. Other attempts produced different failures involving ETL advisory-lock contention and residual deleted-test rows. The recorded result above should therefore be described as the **best recorded run**, not as a fresh all-green run.

## 13. Live HTTP and screenshot evidence

### 13.1 Live checks

- `/api/health`: HTTP 200, healthy, database connected (reverified 2026-12-14).
- authenticated route/H1 checks: `presentation-workspace/04-evidence/research/route-h1-check.txt`.
- authenticated KPI/string checks: `presentation-workspace/04-evidence/research/kpi-http-check.txt`.
- live report tabs were confirmed as overview, warehouse, supplier, procurement, period/sales, and reorder/inventory health (`route-h1-check.txt:16-21,29-30`).

### 13.2 Screenshot candidates

Use the genuine captures in `presentation-workspace/04-evidence/screenshots/`:

| Candidate | Route | Use | Caveat |
|---|---|---|---|
| `01-login.png` | `/auth/login` | Authentication slide | Light theme was forced; source default is dark |
| `02-dashboard.png` | `/` | Main dashboard | KPI values are capture-time values |
| `03-inventory-ledger.png` | `/inventory` | Inventory module | Shows capture-time product count |
| `05-product-form.png` | `/products/new` | Product create | Good primary product-management image |
| `06-suppliers.png` | `/suppliers` | Supplier module | Capture-time supplier count |
| `07-purchase-orders.png` | `/purchase-orders` | PO board | Capture-time PO totals |
| `08-reorder-alerts.png` | `/replenishment/alerts` | Replenishment inset | Distinct from procurement queue |
| `09-procurement-queue.png` | `/reorder-alerts` | Procurement queue | Route slug differs from filename intentionally |
| `10-movements.png` | `/movements` | Movement ledger inset | Capture-time movement count |
| `11-movement-form.png` | `/movements/new` | Movement recording | Good primary movement image |
| `12-reports-overview.png` | `/reports?tab=overview` | Reports inset | Capture-time report values |
| `13`–`17` report tabs | `/reports?tab=...` | Analytics alternatives | Active tabs were pixel/HTTP verified |
| `18-eoq.png` | `/eoq-calculator` | EOQ module | Deterministic calculation, not ML |
| `19-warehouses.png` | `/warehouses` | Warehouse module | Shows 10 assigned/warehouse-dimension locations, not 13 master rows |
| `20-monitoring.png` | `/monitoring` | Monitoring module | ETL result panel is below the captured fold |

**Do not use** `04-inventory-detail.png` as a product-detail image. The product-detail route exists, but the requested ID was absent and the capture shows the inventory ledger plus a “Product not found” toast (`presentation-workspace/04-evidence/screenshot-inventory.md:31`).

All screenshots were captured in forced light theme. The source default is dark (`app/templates/base.html:21-24`).

## 14. Feature-status summary

The complete machine-readable classification is in `presentation-workspace/01-analysis/feature-matrix.json`; the human-readable matrix is in `feature_verification_matrix.md`.

High-level counts from the matrix:

- major user/admin, API, data, security, test, and deployment features are mostly **Implemented**;
- supplier full CRUD, warehouse CRUD, contact support, external integration configuration, alert delivery verification, complete API parity, auto-draft `on_order` behavior, and audit-integrity output are **Partially Implemented**;
- forecasting/anomaly, report submission/review, multi-tenancy, barcode, native mobile, supplier portal, WebSockets, and OAuth login are **Planned-Not Implemented** in the current product;
- production cloud deployment is **Unable to Verify**.

## 15. Risks, inconsistencies, and gaps

1. **Test suite not green:** one audit-chain failure in the best full run; clean current-tree rerun unavailable.
2. **Audit integrity route bug:** `RealDictRow` is unpacked as a tuple (`app/routes/admin/audit_report_routes.py:336-339`), so count values may be wrong.
3. **Health failure-path bug:** `app/routes/api.py:48` references undefined `LOGGER`; healthy path was verified, but the DB-failure branch was not.
4. **Draft PO / `on_order` inconsistency:** old auto-draft paths update `on_order` while the PO contract begins at approval (`app/routes/ui.py:573,618`; `app/database/procedures.sql:675-699`).
5. **Supplier update not exposed:** service/repository support update, but no route does.
6. **Warehouse module is read-only:** no operational warehouse CRUD.
7. **External integration semantics:** the Slack Connect button changes a user flag; real routing depends on environment variables (`app/templates/settings.html:183-197`; `app/services/alert_notifier.py:79-95`).
8. **Historical workflow confusion:** deleted report-workflow files still appear in Git history and stale documentation; current `/reports` is an analytics page, not a submission/review system.
9. **Stale documentation:** `README.md` and `docs/project-analysis/Project_Analysis.md` contain stale trigger counts, procedure names, report-tab descriptions, ML claims, and performance figures.
10. **Mutable live data:** screenshot and database totals differ by capture/query time. Date every number.
11. **Single-node deployment:** one worker/thread profile and in-process caches do not demonstrate horizontal scaling.
12. **No external delivery/penetration verification:** email, Slack, webhook, destructive restore, and production controls are code-reviewed only.
13. **Screenshot theme/default mismatch:** captures are light; source defaults to dark.
14. **Product-detail screenshot defect:** screenshot 04 is invalid for that purpose.

See `analysis_risks_and_gaps.md` for prioritization and safe slide wording.

## 16. Handoff to planning and design

Approved claims can be made for the application factory, layered architecture, product/movement/PO/replenishment/reports/EOQ/monitoring modules, PostgreSQL operational + warehouse model, 84+ stored procedures, ten core triggers, SCD2 history in the `dim_*_scd` tables, incremental ETL and advisory lock, RBAC/CSRF/CSP/rate limiting/idempotency, optional job queue, exports, admin modules, and the exact recorded test result **846 passed / 1 failed / 1 skipped (848 collected)**.

Do not make claims for ML forecasting/anomaly detection, report submission/review, supplier editing, warehouse CRUD, live cloud deployment, external alert delivery, a fresh all-green test run, or “847 passed”. Use screenshot-derived totals only with capture-time labels; prefer the dated database snapshot when a current number is required.
