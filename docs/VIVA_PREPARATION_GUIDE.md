# InventoryLogix — MCA External Viva Preparation Guide

> Project: **InventoryLogix — Inventory Logistics Optimization Dashboard**
> Repository: https://github.com/UmerAnsari-developer/inventory-logix-dashboard
> Deployed: https://inventorylogix-flask-app.onrender.com
> Guide compiled from the actual source tree (not from memory). Every "Implemented" claim below was verified against the repository files listed in the Evidence column.

---

## How to use this guide

1. **Read Part A and Part B first.** The examiner opens with "tell me about your project" and "explain the architecture". Half the viva is won there.
2. **Study Part C (technology-wise) with the code open.** Each technology section ends with "InventoryLogix implementation" that names the actual file.
3. **Part K (question bank)** is organised by topic and by difficulty level (L1–L5). Every answer is a **2–4 paragraph explanation** you can speak — not a one-line key point — with the verified file, function or table named inside it.
4. **Part M (interactive viva)** explains the commands you can type in chat: `START VIVA`, `TECHNOLOGY VIVA`, `PROJECT VIVA`, `MODULE VIVA`, `SCENARIO VIVA`, `RAPID FIRE`, `HARD MODE`, `MOCK EXTERNAL`, `RETEST WRONG ANSWERS`, `EXPLAIN MY MISTAKES`.
5. **Part N** has last-minute revision notes, the demo script and a mock external viva.

> **Edition note:** Where an answer previously only listed the files/modules/services involved, it now carries a multi-paragraph high-impact explanation — see the module-by-module answers in §4 Q9, the layer cooperation block in §7.1, §9.2 Python operations, §23 cross-module integration, the file-map reading guide in the snapshot, and all 166 answers in Part K.

### Claim classification used throughout

| Label | Meaning |
|---|---|
| **Implemented** | Verified in the current repository (file/function referenced). |
| **Conceptual** | A concept you must understand, independent of the project. |
| **Proposed** | Not in the project; safe to present as a future improvement. |
| **Unverified** | Cannot be confirmed from code; do not claim it. |

---

## Verified Project Snapshot (read this before quoting anything in the viva)

### 1. Stack actually present

| Layer | Verified in | Evidence |
|---|---|---|
| Python | `run.py`, `app/` | Flask ≥ 3.0 app factory (`create_app` in `app/__init__.py`) |
| Flask ecosystem | `requirements.txt` | `flask`, `flask-login`, `flask-wtf`, `flask-limiter`, `flask-compress`, `flask-migrate`, `python-dotenv`, `email-validator` |
| Database driver | `requirements.txt` | `psycopg2-binary` (raw SQL + stored procedures, no ORM) |
| PostgreSQL | `app/database/*.sql` | `schema.sql`, `procedures.sql`, `triggers.sql`, `warehouse.sql`, `etl_procedures.sql`, `optimizations.sql`, `auth_pending_table.sql`, `auth_login.sql` |
| Connection pool | `app/database/connection.py` | `psycopg2.pool.ThreadedConnectionPool`, size `DB_POOL_SIZE` (default 20) |
| Templates | `app/templates/` | Jinja2 server-side rendering; `base.html` layout + `{% block %}` inheritance |
| Frontend JS | `app/static/js/` | Vanilla JS: `main.js`, `http-client.js`, `session-handler.js`, `dashboard-3d.js`, `ai-features.js`, `saas-animations.js`, `auth-bg.js` |
| Charts | `app/static/js/vendor/`, `requirements.txt` | Chart.js (`chart.umd.min.js`), Plotly.js (`plotly-2.27.0.min.js`), `plotly` Python package |
| Graphics | `app/static/js/vendor/` | GSAP + ScrollTrigger, Three.js (`three.module.js`) — vendored locally, no CDN scripts |
| Mail | `app/services/mailer.py`, `render.yaml` | Resend HTTPS API first (`RESEND_API_KEY`), stdlib `smtplib` fallback |
| Backup encryption | `app/services/backup_service.py` | `cryptography` — Fernet + PBKDF2HMAC |
| Analytics helpers | `requirements.txt`, `app/services/dataset_service.py` | `pandas` (DataCo dataset loader), `psutil` (system stats) |
| Production server | `run.py`, `render.yaml` | Gunicorn: `workers 1`, `threads 2`, `timeout 120`, health check `/api/health` |
| Deployment | `render.yaml` | Render web service + Render Postgres blueprint |
| Testing | `tests/` | pytest (`pytest.ini` → `testpaths = tests`) |

### 2. Numbers (verified from code, not from the report)

| Item | Verified value | Where |
|---|---|---|
| Tables (operational + warehouse + admin) | 36 `CREATE TABLE` names across the SQL files | `app/database/*.sql` |
| Stored procedures (`sp_*`) | **78** functions | `app/database/procedures.sql` |
| Trigger functions | 11 (validation + audit + session logging) | `app/database/triggers.sql` |
| UI routes | 34 routes on `ui_bp` | `app/routes/ui.py` |
| REST API routes | 28 routes on `api_bp` | `app/routes/api.py` |
| Admin routes | 33 routes across 9 admin blueprints | `app/routes/admin/*.py` |
| Auth routes | 7 routes on `auth_bp` | `app/routes/auth.py` |
| Tests collected by pytest | **842 test items**; last full run: **834 passed, 7 failed (pre-existing), 1 skipped** | `pytest --collect-only -q` on the current tree |
| `ai_bp` routes | **0** — the blueprint exists (`url_prefix="/ai"`) but its only endpoint (EOQ sensitivity surface) was removed | `app/routes/ai.py` |

> **Reconciliation with the project report:** the report mentions *97 pytest tests*. The current repository collects **842** test items (the suite grew after the report). Say it like this: *"The report documented 97 tests at that stage; the current repository has 842 collected tests, of which 834 pass and 7 are known pre-existing failures in rate-limit expectation and job-queue ETL tests."* Never claim a coverage percentage — no coverage report was run as part of this verification.

### 3. Facts people commonly get wrong in this viva

| Common wrong claim | Correct, verified position |
|---|---|
| "We use Redis / Memcached / Flask-Caching." | **Not installed.** Caching is an in-process TTL + LRU cache implemented in `app/utils/cache.py` (`TTLCache`/`CacheProxy`, `OrderedDict`, `threading.Lock`, per-key rebuild lock, hit/miss stats). Safe because the deployment is pinned to **one Gunicorn worker**. |
| "Connection pooling caches query results." | It does not. `ThreadedConnectionPool` reuses **TCP/TLS connections**; query-result caching is the separate `TTLCache` layer. |
| "We use Prophet / ARIMA / Isolation Forest / SPC." | **Not implemented.** There is no forecasting or anomaly-detection code. Present them as **Proposed** (Part E). |
| "We use bcrypt for passwords." | The code comments say "bcrypt", but the actual calls are `werkzeug.security.generate_password_hash()` / `check_password_hash()` (`app/repositories/user_repo.py`). Werkzeug 3's default method is **scrypt** (`scrypt:32768:8:1`); older hashes may be `pbkdf2:*` and Werkzeug verifies both. Say: *"Werkzeug's password hash API (scrypt by default)"*. |
| "We have optimistic locking." | **Not implemented.** Concurrency protection uses: row locks (`SELECT … FOR UPDATE` in `sp_movement_record`, `sp_po_transition`), PostgreSQL advisory locks (ETL single-run, backup restore, login lockout), and a unique-index reservation for idempotency (`idempotency_keys(key, user_id)`). |
| "Idempotency keys are not implemented." | **They are.** `@idempotent()` in `app/utils/idempotency.py` with a reserve-first row in `idempotency_keys` (sp_idempotency_reserve/check/record/cleanup). Accepts `Idempotency-Key`/`X-Idempotency-Key` headers or the hidden `idempotency_key` form field. Replays return header `Idempotency-Replayed: true`; an in-flight duplicate returns `409 DUPLICATE_REQUEST_IN_PROGRESS`. |
| "Rate limiting is stored in Redis." | Flask-Limiter uses `RATELIMIT_STORAGE_URI = "memory://"` (in-process). Per-account login lockout is persisted in the PostgreSQL `rate_limit_state` table (`AuthService`), so it survives workers. |
| "Our database is a microservice." | One Flask monolith, layered internally (`routes → services → repositories → stored procedures`), one PostgreSQL database. |
| "We can handle N concurrent users." | No load test exists. Do not give a number. Explain capacity in terms of workers (1), threads (2), and pool size (20). |
| "The Data Feed runs." | `RunDataFeed`/config flags (`RUN_DATA_FEED`, `DATA_FEED_*`) still exist in `app/config/settings.py`, but `app/services/data_feed_service.py`, its cron migration and its tests were removed. Treat the data feed as **not implemented**. |

### 4. Environment variables you should know by name (`app/config/settings.py`, `render.yaml`)

`SECRET_KEY` (required at startup), `DATABASE_URL` (or `DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASSWORD/DB_SSLMODE`), `FLASK_ENV`, `SESSION_COOKIE_SECURE`, `TRUSTED_HOSTS`, `TRUST_PROXY`, `DB_POOL_SIZE`, `DB_POOL_RECYCLE`, `DB_POOL_TIMEOUT`, `DB_STATEMENT_TIMEOUT_MS`, `DB_LOCK_TIMEOUT_MS`, `MAX_CONTENT_LENGTH_MB`, `ADMIN_SESSION_TIMEOUT_MINUTES` (30), `PASSWORD_RESET_TTL_MINUTES` (5), `RESEND_API_KEY`, `SMTP_HOST/PORT/USERNAME/PASSWORD`, `MAIL_FROM`, `MAIL_USE_TLS`, `ALERT_EMAIL_ENABLED`, `ALERT_EMAIL_RECIPIENTS`, `SLACK_WEBHOOK_URL`, `ALERT_WEBHOOK_URL`, `BACKUP_ENCRYPTION_KEY`, `JOB_QUEUE_ENABLED`, `RUN_ETL_ON_STARTUP`, `RUN_REPAIR_SQL_ON_STARTUP`, `RENDER_EXTERNAL_HOSTNAME`, `RENDER_INSTANCE_ID`.

### 5. Where things live (quick file map for the viva)

```
run.py                         entry point: create_app(); dev = debug server, prod = Gunicorn (1 worker, 2 threads)
app/__init__.py                application factory: config, extensions, blueprints, hooks, error handlers, bootstrap
app/config/settings.py         Config / DevelopmentConfig / ProductionConfig / TestingConfig
app/extensions.py              login_manager, csrf (CSRFProtect), limiter (Limiter, 200/min default)
app/models.py                  UserProxy (Flask-Login UserMixin over a RealDictRow)
app/database/connection.py     pool, _RetryOnceCursor, get_cursor, bootstrap/init/seed/etl helpers
app/database/procedures.sql    78 sp_* functions (all CRUD + PO state machine + movement recording + idempotency)
app/database/triggers.sql      trg_validate_movement + audit/Login/session triggers + app.current_user_id()
app/database/etl.py            run_etl(): advisory lock, 4 stages, per-stage commits, watermark
app/database/warehouse.sql     star schema: dims (SCD2) + facts (movement_daily, inventory_daily, audit_daily, logins, sessions, signups)
app/routes/{auth,ui,api,ai}.py + app/routes/admin/*.py   blueprints
app/routes/openapi.py          OpenAPI 3.0 spec served at /api/openapi.json (contract-tested)
app/services/*.py              business logic (movement, po, replenishment, eoq, auth, backup, job_queue, monitoring, ...)
app/repositories/*.py          thin DB wrappers; SQL lives in stored procedures
app/utils/{cache,idempotency,helpers}.py   TTL cache, idempotency decorator, EOQ/format helpers
app/security/{headers,roles,validators,dberrors,audit}.py   CSP/headers, RBAC, validation, DB error mapping, audit decorator
app/static/js/main.js          shared UI behaviour (modals, duplicate-submit guard, data-confirm, novalidate validation)
```

**How to read this file map in the viva.** The map is a request map, not a directory listing: when the examiner asks "where does X happen?", follow one vertical slice downwards — `app/routes/*` receives HTTP, `app/services/*` owns business rules and error messages, `app/repositories/*` translates method calls into `sp_*` procedure calls through `get_cursor`, and `app/database/*.sql` holds the procedures, triggers and schema that PostgreSQL executes. Anything that looks like a rule ("stock cannot go negative", "PO cannot jump from draft to received", "movement must be attributed to a user") lives in the database layer; anything that looks like a message ("Add at least one product for this supplier") lives in the service layer; anything that looks like a response (redirect, flash, JSON envelope) lives in the route layer.

The cross-cutting files are the second half of the story: `app/__init__.py` wires the whole graph (extensions, blueprints, hooks, error handlers, bootstrap), `app/extensions.py` holds the singleton objects (LoginManager, CSRFProtect, Limiter), `app/security/*` holds rules that apply to every request (CSP headers, role decorators, validators, DB error translation, audit decorator), and `app/utils/*` holds reusable infrastructure (TTL caches, idempotency decorator, EOQ/format helpers, JSON envelope builders). When you know which of these four groups a file belongs to, you can predict what an examiner's "what happens if..." question will touch.

The test files mirror the same structure: tests for services/validators (`test_services.py`, `test_security.py`), for routes and form contracts (`test_form_endpoints.py`, `test_api.py`, `test_roles.py`), for infrastructure (`test_cache.py`, `test_database.py`, `test_openapi_contract.py`, `test_frontend_mitigations.py`) and for failure injection (`test_issue03_regressions.py`, `test_backup_encryption.py`). If you can point from a route to its service, its repository, its procedure and its test in one sentence each, you can survive almost any implementation question.

---

# PART A — PROJECT UNDERSTANDING AND DEFENCE

## 4. Project Introduction and Motivation

### Q1. What is InventoryLogix?

**Direct answer:** InventoryLogix is a web-based inventory management and logistics optimization dashboard built with Flask and PostgreSQL. It centralises product/SKU records, suppliers, purchase orders and stock movements, then turns that operational data into reorder alerts, EOQ (Economic Order Quantity) suggestions and dashboard analytics.

**Concept explanation:** An inventory system has two jobs. First, *record keeping*: what do we have, where, who supplies it, what moved and when. Second, *decision support*: what should we reorder, how much, from whom, and what is the financial exposure. Most basic CRUD systems stop at the first job. InventoryLogix does both: the operational tables (`products`, `suppliers`, `purchase_orders`, `movements`) are the single source of truth, and a star-schema warehouse (`dim_*`, `fact_*`) plus Python/SQL analytics power the dashboard and reports.

**Internal working (high level):** An HTTP request reaches Flask → a blueprint route (`auth_bp`, `ui_bp`, `api_bp`, admin blueprints) → a service validates and orchestrates → a repository calls a PostgreSQL stored procedure through psycopg2 using a pooled connection → the result is rendered by Jinja2 (HTML) or returned as JSON (`{success, data}`) → the browser displays it, and Chart.js/Plotly draw charts from data injected into the page or fetched via `fetch`.

**InventoryLogix implementation (Implemented):**
- Operational tables: `app/database/schema.sql` (`products`, `suppliers`, `purchase_orders`, `goods_receipts`, `movements`, `users`, `notifications`, `audit_log`, `idempotency_keys`, `job_queue`, `system_backups`, `user_sessions`, `password_reset_tokens`, `rate_limit_state`, `user_settings`, `system_config_overrides`, `scheduled_audit_reports`, `model_monitoring_alerts`, `auth_pending`).
- Warehouse: `app/database/warehouse.sql` (`dim_date`, `dim_product`, `dim_supplier`, `dim_warehouse`, `dim_user` + SCD2 tables `dim_product_scd`, `dim_supplier_scd`, `dim_warehouse_scd`; facts `fact_movement_daily`, `fact_inventory_daily`, `fact_audit_daily`, `fact_login_events`, `fact_session_activity`, `fact_signup_events`).
- Logic layer: `app/services/` (e.g. `movement_service.py`, `po_service.py`, `replenishment_service.py`, `eoq_service.py`, `auth_service.py`).
- Presentation: `app/templates/` (Jinja2) and `app/static/` (CSS/JS, Chart.js, Plotly.js, GSAP, Three.js).

**Limitations:** Single-process deployment profile (1 Gunicorn worker); no ML forecasting/anomaly detection; the `ai` blueprint currently has no routes; no external cache like Redis.

**Examiner follow-up:** "You said decision support — show me one decision the system makes and how." → Reorder alerts: a product is flagged when `current_stock <= reorder_point AND on_order <= 0` (SQL in dashboard route and `sp_product_low_stock`); the suggested quantity is `max(EOQ, deficit)` where `deficit = max(0, reorder_point - (current_stock + on_order))` (`app/services/replenishment_service.py::calculate_replenishment_qty`).

**Ideal spoken answer:** *"InventoryLogix is a Flask + PostgreSQL web application for multi-warehouse inventory control. It stores products, suppliers, purchase orders and every stock movement, and enforces stock correctness in the database with a row-locked stored procedure. On top of that operational data it computes reorder alerts and EOQ-based order quantities, and it renders dashboards and reports from a small star-schema warehouse that an ETL pipeline keeps up to date."*

---

### Q2. What problem does the project solve?

**Direct answer:** It solves the problem of fragmented, spreadsheet-style stock records where nobody knows what to reorder, how much to order, or why stock went negative.

**Concept explanation:** In a manual system three failures repeat: (1) *no single source of truth* — quantities live in multiple sheets; (2) *reactive ordering* — you notice the stockout after it happens; (3) *no audit trail* — nobody can explain how a number changed. InventoryLogix addresses each: one PostgreSQL database; reorder alerts from reorder points; an auditable movement ledger with database triggers; EOQ to size the order.

**Practical example:** Warehouse WH-Pune has 16 units of `BOS-GBH-226` with a reorder point of 31. The dashboard query `COUNT(*) FILTER (WHERE current_stock <= reorder_point AND on_order <= 0)` raises a reorder alert; the replenishment page shows deficit = 31 − 16 = 15 and suggested quantity = max(EOQ, 15). The manager creates a draft PO for the supplier (Bosch India), approves it, moves it to in-transit, and receives it; receiving inserts an IN movement and updates stock.

**InventoryLogix implementation (Implemented):** `sp_product_low_stock`; `ReplenishmentService.calculate_replenishment_qty`; `sp_movement_record`; `sp_po_transition`; `/replenishment/alerts`, `/reorder-alerts`, `/purchase-orders` routes in `app/routes/ui.py`.

**Examiner follow-up:** "What happens if a purchase order is approved — does that change current stock?" → No. Approving increases `on_order` by `po.quantity` (`sp_po_transition`). `current_stock` changes only when goods are received (stock IN movement) or a movement is recorded.

---

### Q3. Why was this project selected?

**Direct answer:** Inventory + logistics is a data-heavy, rule-heavy domain that needs everything an MCA project should demonstrate — relational modelling, transactions, concurrency control, security, analytics, and a real deployment — rather than being a simple form-and-table CRUD application.

**InventoryLogix implementation:** the project exercises: stored procedures and triggers; row-level locks; an ETL pipeline into a star schema; authentication/RBAC/CSRF/rate limiting/CSP; idempotent write endpoints; background job queue; backups with encryption; pytest suite of 842 collected tests.

**Examiner follow-up:** "Why not a simple library management CRUD?" → A CRUD project rarely forces you to handle *concurrent stock updates* or *audit consistency*. InventoryLogix's core invariant — stock must never go negative, and every change must be traceable — is what makes it non-trivial (`sp_movement_record` locks the product row with `SELECT … FOR UPDATE` and raises `Insufficient stock: have % need %`).

---

### Q4. What motivated its development?

**Direct answer:** The need to demonstrate that "optimization" can be real: not just showing charts, but applying a formula (EOQ), turning it into an actionable draft purchase order, and measuring the difference against a manual ordering baseline.

**InventoryLogix implementation:** `ai_savings` KPI in the dashboard route (`app/routes/ui.py`) compares, per product, the cost of ordering monthly (`D/12` per order) against the EOQ-optimal annual cost `(D/Q)*S + (Q/2)*H`, and sums the positive savings. The EOQ formula itself is `calculate_eoq()` in `app/utils/helpers.py` and `EOQService.per_product_table()` in `app/services/eoq_service.py`.

---

### Q5. Why is inventory management important?

**Direct answer:** Inventory ties up working capital and determines whether you can satisfy demand. Too much stock wastes money and warehouse space; too little causes stockouts and lost sales. Good management balances the two and keeps records accurate enough to trust.

**Conceptual connections you should be able to define:** stock on hand, reorder point, safety stock, lead time, carrying cost, ordering cost, stock turnover, stockout, ABC classification.

**Examiner follow-up:** "Which of those concepts does your project actually implement?" → Reorder point (column + alerts), lead time (supplier `lead_days`), ordering cost and holding cost (columns used by EOQ), ABC analysis (dashboard SQL ranking SKUs by value), stock turnover ratio by category (`cogs / avg inventory` in the dashboard route), safety stock (optional field in the replenishment calculation). *Not implemented:* automatic lead-time demand forecasting.

---

### Q6. Why is a web-based inventory system useful?

**Direct answer:** It lets multiple roles (viewer, manager, admin) work on the same live data from any browser, with a single server enforcing validation, permissions and audit rules instead of trusting each client.

**InventoryLogix implementation:** Server-side rendering via Jinja2 + JSON API (`/api/*`) for dynamic pieces; all writes require login plus `write_roles_required` (admin/manager); validation is server-side (client hints exist but `novalidate` forms are re-validated by `main.js` and by services); CSRF tokens protect forms; CSP with per-request nonce restricts scripts to same-origin.

**Examiner follow-up:** "Can a viewer just call the POST URL directly?" → No. Every mutating route is stacked `@login_required` then `@write_roles_required` (or `@roles_required`), which aborts with 403 before the handler runs (`app/security/roles.py::roles_required`). Hidden buttons are a UX feature, not a security control.

---

### Q7. What are the major objectives?

**Direct answer (numbered, say four or five):**
1. Maintain accurate, auditable inventory records (products, movements, suppliers, purchase orders) in PostgreSQL with integrity enforced at the database level.
2. Enforce security: authentication, role-based authorization, CSRF, rate limiting, hashed passwords, CSP headers.
3. Provide decision support: reorder alerting, EOQ calculation, replenishment suggestions and draft purchase orders.
4. Provide analytics: a dashboard with KPIs and charts, and a reports module backed by a star-schema warehouse built by ETL.
5. Deliver a production-deployable app on Render with Gunicorn.

---

### Q8. Who are the intended users?

**Direct answer:** Three role tiers stored in `users.role` — `viewer`, `manager`, `admin` — plus a finer organisational hierarchy in `users.job_role` (10 exposed job roles from `JOB_ROLES` in `app/security/roles.py`).

| Role | Can do | Verified by |
|---|---|---|
| viewer | Read dashboards, inventory, reports; cannot mutate | `WRITE_ROLES = ("admin", "manager")`; tests in `tests/test_roles.py` |
| manager | All writes on products, movements, suppliers, purchase orders | `@write_roles_required` |
| admin | Manager rights + admin area (`/admin/*`: users, backups, audit reports, notifications, log viewer, exports, activity analytics) and admin session timeout | `app/routes/admin/*`; middleware in `create_app` |

**Examiner follow-up:** "What is the difference between `users.role` and `users.job_role`?" → `role` is the coarse permission tier used by decorators (`admin/manager/viewer`, enforced by CHECK constraint). `job_role` is a hierarchy role used with `ROLE_PERMISSIONS` and `permission_required(...)`; `reporting_manager_id` is only an organisational visibility relationship, never a permission.

---

### Q9. What are the major functional modules?

| Module | Main routes (verified) | Core files |
|---|---|---|
| Authentication | `/auth/login`, `/auth/register`, `/auth/forgot-password`, `/auth/reset-password/<token>`, `/auth/logout`, `/auth/check-username`, `/auth/check-email` | `app/routes/auth.py`, `app/services/auth_service.py` |
| Dashboard | `/`, `/api/dashboard/live` | `app/routes/ui.py`, `app/templates/dashboard.html` |
| Inventory (products) | `/inventory`, `/products/new`, `/products/<id>/edit`, `/products/<id>/delete`, `/products/<id>` | `app/routes/ui.py`, `app/services/product_service.py`, `app/repositories/product_repo.py` |
| Suppliers | `/suppliers` (GET/POST), `/suppliers/<id>/delete` | `supplier_service.py`, `supplier_repo.py`, `suppliers.html` |
| Purchase orders | `/purchase-orders` (GET/POST), `/purchase-orders/<id>/status`, `/purchase-orders/<id>/receive` | `po_service.py`, `po_repo.py`, `purchase_orders.html` |
| Movements | `/movements/new`, `/movements`, `/movements/export` | `movement_service.py`, `movement_repo.py` |
| Reorder / replenishment | `/reorder-alerts`, `/reorder-alerts/auto-draft`, `/reorder-alerts/<product_id>/mark-ordered`, `/replenishment/alerts`, `/replenishment/dashboard`, `/replenishment/draft-po`, `/replenishment/product/<id>` | `replenishment_service.py`, `reorder_alerts.html`, `replenishment_*.html` |
| EOQ calculator | `/eoq-calculator`, `POST /api/eoq/calculate` | `eoq_service.py`, `utils/helpers.py::calculate_eoq` |
| Reports & warehouse | `/reports`, `/warehouses` | `app/routes/ui.py`, fact tables, `etl.py` |
| Monitoring | `/monitoring`, `/monitoring/run-etl` | `monitoring_service.py`, `model_monitoring_alerts` |
| Notifications | `/notifications`, `/notifications/<id>`, `POST /api/notifications/<id>/read`, `/api/notifications/read-all` | `notification_service.py`, `notification_repo.py` |
| Settings | `/settings`, `GET/PUT /api/settings` | `settings_service.py`, `settings_repo.py` |
| Admin | `/admin/*` (9 blueprints: dashboard, users, backups, audit reports, notification center, log viewer, exports, user activity, user activity analytics) | `app/routes/admin/*.py` |
| REST API / docs | `/api/*`, `/api/openapi.json` | `app/routes/api.py`, `app/routes/openapi.py` |

**Module-by-module, what each one actually does (say this, don't just read the file names).** Authentication owns identity: `AuthService.authenticate` verifies the password hash under a two-gate lockout (memory + `rate_limit_state`), creates a `user_sessions` row via `sp_auth_finish`, and returns a `session_token` that the route stores in the Flask session; password reset tokens are random, stored only as SHA-256 hashes with a 5-minute TTL (`password_reset_tokens`, `sp_reset_token_*`). Inventory (products) is the catalogue: `ProductService.validate_payload` enforces the SKU pattern, name/category/warehouse limits, positive finite price and the all-or-none EOQ trio; create/update call `sp_product_create`/`sp_product_update` (update never touches stock); delete is soft (`deleted_at`) and every write busts `products_cache`, `dashboard_cache`, `reports_cache`, `api_cache` etc. through `cache_bust_products()`.

Suppliers and purchase orders are the procurement chain: a supplier is created with at least one product in one transaction (`SupplierRepository.create_with_products`, `sp_supplier_create` + `sp_product_create`), names are unique among active suppliers (case-insensitive pre-check + partial unique index `uq_suppliers_name_live`), and the PO form filters products by the chosen supplier via `GET /api/products/by-supplier/<id>` with a server-side re-check. A purchase order moves `draft → approved → in_transit → received/cancelled` inside `sp_po_transition`: approval adds to `products.on_order`, cancellation releases the unreceived remainder, receiving writes a `goods_receipts` row and an IN movement in the same transaction. Movements (`MovementService.record` → `sp_movement_record`) are the only ordinary path that changes `current_stock`, under a `SELECT … FOR UPDATE` row lock with the `Insufficient stock` guard, and triggers write `audit_log` rows attributed via the `app.current_user_id` GUC.

The intelligence and analytics modules sit on top: Reorder/Replenishment computes candidates (`reorder_point > current_stock + on_order`), the deficit `max(0, ROP − (stock + on_order))`, EOQ and `suggested_qty = max(EOQ, deficit)`, and can create a draft PO (rejecting products without a supplier or with an existing draft PO); the EOQ calculator serves the per-product table (`EOQService.per_product_table`, cached under `eoq_cache`) and formula endpoint (`POST /api/eoq/calculate`); the dashboard runs SQL aggregates (inventory value, reorder counts, units today vs 30-day average, category mix, ABC by value, turnover, slow movers) plus Python (`stock_health %`, `ai_savings` vs monthly ordering) and caches the context for 300 s; ETL (`app/database/etl.py` `run_etl`, advisory-locked, stage-wise commits) fills the star schema (`dim_*`, `fact_*`) that `/reports` and `/warehouses` read through `reports_cache` (1 hour); Monitoring exposes DB/ETL state and manual ETL, Notifications/Settings are small CRUD modules, and the admin area bundles user management, encrypted backups (`backup_service.py` with Fernet + PBKDF2), audit reports, log viewer, exports and activity analytics behind admin-only decorators and the 30-minute admin session timeout.

**Examiner follow-up:** "Where is the OpenAPI file written?" → It is not a YAML file; the paths are a Python list `_PATHS` in `app/routes/openapi.py`, served as JSON at `/api/openapi.json`, and `tests/test_openapi_contract.py` fails the build if the live `url_map` and the spec drift apart.

---

### Q10. Difference between inventory management and inventory optimization?

**Direct answer:** Management is *recording and controlling* stock (levels, movements, suppliers, orders). Optimization is *choosing the best quantity/timing* (how much to order, when, at what cost). Management answers "what do we have?"; optimization answers "what should we do?".

**InventoryLogix implementation:** Management = products/suppliers/POs/movements tables and transactions. Optimization = EOQ (`sqrt(2DS/H)`), reorder point + deficit logic (`max(EOQ, deficit)`), and the dashboard's savings estimate comparing monthly ordering vs EOQ ordering. *Proposed (not implemented):* demand forecasting, dynamic reorder points, quantity-discount optimisation.

---

### Q11. How is InventoryLogix different from a basic inventory management application?

Five verified differences:
1. **Database-enforced correctness** — movements are validated and applied inside `sp_movement_record` (row lock, negative-stock guard), not in application code alone; a trigger `trg_validate_movement` validates the referenced product/type; an audit trigger `trg_log_movement_create` records changes.
2. **Optimization layer** — EOQ service, reorder suggestions, draft PO generation.
3. **Analytics warehouse** — ETL builds SCD Type 2 dimensions and daily fact tables, used by the Reports page; the dashboard also computes ABC analysis, stock turnover, slow movers.
4. **Production hardening** — idempotent write endpoints (`@idempotent`), per-account login lockout stored in PostgreSQL, CSP with nonce, rate limits, encrypted backups, job queue with `FOR UPDATE SKIP LOCKED` claiming.
5. **Test suite** — 842 collected tests (834 passing in the verified run).

---

### Q12. What role does data analytics play?

**Direct answer:** Two roles: (a) *operational analytics* computed directly from the operational tables (dashboard KPIs such as inventory value, reorder risk, units moved today, stock health, ABC analysis, turnover, slow movers, top demand); (b) *warehouse analytics* over the star schema (`fact_movement_daily` joined to `dim_product` on `dp.sku = p.sku`, filters by warehouse/category/date) that makes the heavy Reports queries cheap enough and caches their results (`reports_cache`, TTL 3600s).

**Examiner follow-up:** "What is a fact table and a dimension table here?" → Fact = measurable events at a grain (`fact_movement_daily`: one row per product/warehouse/date with quantities in/out); Dimension = descriptive context (`dim_product`, `dim_supplier`, `dim_warehouse`, `dim_date`). SCD Type 2 (`dim_product_scd` etc.) keeps history rows so attribute changes are not lost.

---

### Q13. Functional vs non-functional requirements

**Functional (verified by routes/tests):**
- Register/login/logout/password reset; role-based access; admin user management.
- Product CRUD with validation (SKU pattern, price, warehouse), soft delete.
- Supplier create (requires ≥1 product row) / delete (soft), unique active supplier name.
- Movement recording with type IN/OUT/ADJUSTMENT/RETURN and stock validation.
- Purchase order creation, status transitions, goods receipt.
- Reorder alerts, auto-draft PO, mark ordered; replenishment dashboard/alerts.
- EOQ calculator (single + per-product table).
- Dashboard KPIs, warehouses page, reports (5 tabs), notifications, settings.
- REST API with envelope format and OpenAPI spec; CSV exports; admin backups/audit reports/log viewer.
- Monitoring page + manual ETL trigger.

**Non-functional (verified):**
- *Security:* password hashing, CSRF, rate limits (login 5/min, register 5/min, reset 5/hour, global 200/min), lockout after 5 failures for 15 min, CSP nonce, security headers, HSTS when secure cookies enabled.
- *Reliability:* pool with stale-connection retry once, statement timeout 60s, lock timeout 5s, advisory lock for ETL.
- *Performance:* in-process TTL cache with prefix invalidation; fact tables; pagination on lists; gzip via Flask-Compress; slow-request logging > 1s.
- *Maintainability:* layered architecture, 842 tests, OpenAPI contract tests, coding conventions.
- *Deployability:* Render blueprint, `/api/health` health check.

---

### Q14. Inputs and outputs

| Inputs | Where | Outputs |
|---|---|---|
| Login credentials | `/auth/login` form (POST) | Session cookie, redirect to role home |
| Product form data | `/products/new`, `/products/<id>/edit` | DB rows + flash + redirect; JSON in API |
| Movement (product, type, quantity, reference, notes) | `/movements/new`, `POST /api/movements` | New movement row, updated stock, audit entries |
| Supplier + product rows | `/suppliers` POST (repeated fields) | Supplier row + product rows in one transaction |
| Purchase order (supplier, product, quantity, unit cost, status, ETA) | `/purchase-orders` POST | PO row; status changes adjust `on_order` |
| Receipt (quantity, location, notes) | `/purchase-orders/<id>/receive` | Goods receipt + IN movement |
| EOQ inputs (D, S, H, optional lead time/safety stock) | `/eoq-calculator`, `POST /api/eoq/calculate` | EOQ value, orders/year, total cost |
| Report filters (warehouse, category, date range) | `/reports` | Charts/tables from fact tables |
| Idempotency key | header or hidden form field | Replayed response on retry |

**Outputs:** HTML pages (Jinja2), JSON envelopes `{success, data|error}` with status codes, CSV exports, email (password reset), notifications rows, audit_log rows.

---

### Q15. Limitations of the current implementation (say these honestly)

1. **Single-worker deployment** (`workers 1` in `render.yaml` and `run.py`): the in-process TTL cache and `memory://` rate-limiter store are exact because there is one process. Scaling to multiple workers requires an external cache/store (e.g. Redis) — **Proposed**.
2. **No forecasting / anomaly detection** — Prophet, ARIMA, Isolation Forest, SPC are not implemented (`ai_bp` has no routes).
3. **EOQ assumptions** — constant deterministic demand, no quantity discounts, no warehouse capacity constraints, no lead-time variability.
4. **No optimistic locking**; concurrency safety relies on row locks inside stored procedures and advisory locks for ETL/restore/login lockout.
5. **Single database** — no read replicas, no failover.
6. **No load test evidence** — capacity is not measured.
7. **No full-text search / advanced filtering** on every list; pagination is offset-based.
8. **Alerts default to DB-only** unless email/Slack/webhook env vars are configured.
9. **No coverage report** was generated; test count is not a coverage claim.
10. **The "AI savings" KPI** is a deterministic EOQ-vs-baseline comparison, not machine learning.

---

### Q16. Improvements for a future version (Proposed)

- Redis for rate limiting and caching across multiple Gunicorn workers; horizontal scaling behind a load balancer.
- Forecasting service (Prophet/ARIMA) for demand → dynamic reorder points; anomaly detection on movement patterns (Isolation Forest / SPC control charts).
- Optimistic locking (`version` column) or `SERIALIZABLE` where needed, plus explicit idempotency on every mutating API.
- Multi-factor authentication; session rotation; audit log hash-chaining.
- Materialised views / incremental ETL (currently full/incremental stages with watermark) and partitioned fact tables.
- API streaming export and cursor-based pagination.
- Automated backup verification and point-in-time recovery.
- CI pipeline running the same pytest suite (including the 7 known failures fixed).

---

### Q17. Explain the project in 30 seconds, 1 minute, 2 minutes

**30 seconds:** *"InventoryLogix is a Flask and PostgreSQL inventory dashboard. It records products, suppliers, purchase orders and every stock movement. Stock can never go negative because movements run inside a row-locked PostgreSQL procedure. On top of that data it computes reorder alerts and EOQ order quantities, builds a star-schema warehouse with an ETL pipeline, and shows the results in dashboards and reports. It has role-based security, idempotent write endpoints, and is deployed on Render with Gunicorn."*

**1 minute:** Add: *"The architecture is layered: Flask blueprints → services → repositories → stored procedures in PostgreSQL via psycopg2 with a ThreadedConnectionPool. Security includes Flask-Login sessions, RBAC, CSRF, Flask-Limiter rate limits, per-account lockout stored in the database, and a strict CSP with per-request nonces. Performance uses in-process TTL caches with write-driven invalidation and a fact-table warehouse for reports. The test suite has 842 collected tests."*

**2 minutes:** Add the workflow: *"A manager records an OUT movement; `sp_movement_record` locks the product row, checks stock, writes the movement and the trigger writes the audit log. The next dashboard load counts reorder candidates, computes units moved today against a 30-day average, and estimates savings from EOQ. For replenishment, a product with current stock + on-order below its reorder point gets a suggested quantity of max(EOQ, deficit); the manager can create a draft purchase order; approving it increments on_order; receiving it inside an in-transit PO creates a goods receipt and an IN movement. The ETL pipeline copies operational data into daily fact tables and SCD2 dimensions for the warehouse and reports."*

---

### Q18. Why is this a meaningful MCA project?

**Direct answer:** It integrates the whole MCA syllabus in one working, deployed system — relational database design (normalisation, constraints, star schema), database programming (78 stored procedures, triggers, locks, transactions), backend engineering (Flask app factory, blueprints, services), security (auth, RBAC, CSRF, CSP, rate limiting, secure hashing), frontend (Jinja2, vanilla JS, Chart.js, Plotly), software engineering (layered architecture, 842 tests), and deployment (Gunicorn on Render).

---

### Project defence pack

**Problem identification:**
- Stock records are error-prone and un-auditable → database-enforced movement recording + triggers.
- Reordering is guesswork → reorder points + EOQ + replenishment suggestions.
- Reporting is slow/adhoc → star-schema facts + report caching.
- Unauthorised changes are easy → RBAC + audit trail.

**Existing-system limitations:** spreadsheets lack concurrency control, foreign keys, transactions, role separation and audit trails; generic CRUD demos lack decision support and database invariants.

**Proposed solution:** a single Flask + PostgreSQL monolith with database-enforced invariants and an analytics layer.

**Feasibility:** technical (Python/PostgreSQL/Flask are mature), economic (free-tier Render, open source), operational (single command bootstrap via `bootstrap_database()`/`migrate.py`), schedule (all modules written).

**Strengths:** DB-level integrity (`sp_movement_record`, `sp_po_transition`, triggers), strong security defaults, analytics depth, tests, production deployment.
**Limitations:** single worker, no ML, no load test, EOQ assumptions (see Q15).

**Technical challenges faced (each is a great story with verified evidence):**
1. *Stale pooled connections* → `_RetryOnceCursor` retries the first execute once on `InterfaceError`/`OperationalError` (not `QueryCanceled`), evicts and reconnects (`connection.py`).
2. *Double-submitted forms / retries* → idempotency decorator with a reserve-first row keyed `(key, user_id)` (unique index), fixing the check-then-act race.
3. *Concurrent ETL runs* → session-level PostgreSQL advisory lock `pg_try_advisory_lock(_ETL_LOCK_KEY)`; concurrent runs skip.
4. *Pool exhaustion* → `PoolError` handler fires a deduplicated system alert (`_alert_pool_exhausted`) before re-raising.
5. *SQL injection* → all queries parameterised (`%s` placeholders), never string concatenation.
6. *Cache staleness* → broad prefix invalidation (`cache_bust_products/movements/purchase_orders/suppliers`) after mutations.
7. *Extraction of audit context in triggers* → `app.current_user_id` set per transaction via `set_config(..., true)` and read by `current_app_user_id()` in triggers.
8. *Template injection/XSS* → Jinja autoescaping, no `|safe` on user data, CSP nonce, inline-handler ban.

**Most difficult module:** the purchase-order/movement transaction chain (`sp_po_transition` + goods receipt + stock movement + on_order bookkeeping) because it spans state machine rules, row locks, partial receipts and idempotency.

**Lessons learned:**
- Put invariants in the database (row locks/procedures), not only in Python.
- Thread/process concurrency must be designed explicitly (locks, idempotency, advisory locks).
- Caching requires an invalidation strategy, not just a TTL.
- Security is layered: authentication, authorization, CSRF, input validation, headers, rate limits, lockout.
- A test suite is what made refactoring safe.

---

## 5. Complete Application Walkthrough (live demo script in Part N)

For each step: *user action → frontend → Flask route → validation → DB access → response → error path.*

### 5.1 Opening the application
- **User:** visits `/`.
- **Flask:** `ui.dashboard()` (`app/routes/ui.py`). If `current_user.is_authenticated` is false → renders `landing.html` with `_landing_stats()` (real aggregates: SKU count, inventory value, reorder count, suppliers, warehouses, units today, 12-month series, open POs). If authenticated → builds the dashboard context (KPI SQL, ABC analysis, turnover, slow movers, top demand) and renders `dashboard.html`.
- **Frontend:** `auth-bg.js` (Three.js background module, imported via an import map pointing at the local vendored `three.module.js`), inline scripts with `nonce="{{ csp_nonce }}"`, Chart.js/Plotly scripts loaded from `app/static/js/vendor/`.
- **Error path:** if a DB query fails, handlers rollback via `get_cursor` and the 500 handler logs and renders `errors/500.html` (or a DB-free fallback page).

### 5.2 User authentication (login)
- **User:** submits username/password to `POST /auth/login`.
- **Limiter:** `@limiter.limit("5 per minute")` on the route; plus `AuthService` lockout: `MAX_FAILED_ATTEMPTS = 5`, `LOCKOUT_MINUTES = 15`, Gate 1 in memory (`_failed_logins`, guarded by `_failed_logins_lock`) and Gate 2 in PostgreSQL `rate_limit_state` (`sp_check_rate_limit`, `sp_record_failed_attempt`, `sp_clear_rate_limit`).
- **Service:** `AuthService.authenticate()` calls `sp_auth_start(username, ip, user_agent)` to fetch user + stored hash + nonce, verifies the password with `UserRepository.verify_password()` (`werkzeug.security.check_password_hash`), then calls `sp_auth_finish(nonce, True, ...)` which creates the session row (`user_sessions`) and returns a `session_token`.
- **Route:** `login_user(user)` — **no `remember=True`** (browser-session cookie only), stores `session["session_token"]`.
- **On every request:** `@login_manager.user_loader` loads the user by id; if a `session_token` exists it calls `UserRepository.find_by_id_with_session(uid, token)`; if the session is no longer active (logout, password reset, admin revoke) it clears `_user_id`, `_fresh`, `session_token` and treats the user as anonymous.
- **Errors:** wrong password → `AuthError("Invalid username or password.")` flashed; lockout → locked message with remaining minutes; unauthenticated access to a protected route → redirect to login (HTML) or `401 UNAUTHORIZED` JSON for `/api/*` (`unauthorized_handler` in `create_app`).

### 5.3 Dashboard loading
- **Flask:** `ui.dashboard()` runs cached builder `dashboard_cache.get_or_set(dash_key, _build)` where `dash_key = f"dashboard:{date.today().isoformat()}"` (TTL 300 s). `_build()` runs SQL: total SKUs; `SUM(current_stock * unit_price)` inventory value; reorder count with threshold-based critical/warning using `SettingsService.threshold_pcts()`; units moved today; 30-day average (excluding today) for the delta; previous-month inventory delta; category mix; top demand; slow movers; turnover; ABC analysis; `ai_savings` computed in Python from EOQ rows.
- **Frontend:** `dashboard.html` renders KPI cards; charts receive data via Jinja-rendered `data-*` attributes / inline JSON with nonce; `dashboard-3d.js` handles tilt/animations (respecting reduced motion).

### 5.4 Accessing modules
Navigation is role-gated in templates (`base.html` hides admin links from non-admin users), but the real check is server-side: `@login_required` + `@write_roles_required`/`@roles_required`/`@permission_required`. Admin pages live under `/admin/*` (9 blueprints) and the `_enforce_admin_session_timeout` before-request hook aborts with 403 when an admin's `admin_last_activity` is older than `ADMIN_SESSION_TIMEOUT_MINUTES` (30).

### 5.5 Creating and viewing inventory records
- **List:** `GET /inventory` → paginated `ProductRepository.list(...)` (`sp_product_list`) with optional search/category/warehouse/status filters; results decorated by `_decorate()` (stock status via `stock_status()`, EOQ via `calculate_eoq`, runway percentages).
- **Create:** `POST /products/new` → route builds payload → `ProductService.create(payload)` → `validate_payload()` (SKU via `validate_sku`, name 2–150, category ≤ 80, warehouse required ≤ 80, unit price > 0 and finite, stock/reorder integer and non-negative, EOQ trio all-or-none) → duplicate SKU check (`ProductRepository.find_by_sku`) → `sp_product_create`. Unique violations are mapped to `ProductError("SKU already exists.")` via `security/dberrors.is_unique_violation`.
- **Update:** `POST /products/<id>/edit` → `ProductService.update()` → `sp_product_update` (stock not updated here; DB-021 comment: `current_stock` changes only via movements).
- **Delete:** `POST /products/<id>/delete` → `sp_product_delete` (soft delete: sets `deleted_at`; live views filter `deleted_at IS NULL`).
- **Cache:** `cache_bust_products()` invalidates products/dashboard/reports/global/api/landing/replenishment caches.

### 5.6 Managing suppliers
- `GET /suppliers` renders cards from `SupplierRepository.list_all()` (`sp_supplier_list_all`, active only, with spend formatting).
- `POST /suppliers` collects repeated `product_*` fields via `_supplier_product_payloads()`; validates the supplier (`SupplierService.validate_payload`: name 2–150 unique case-insensitively among active rows, location ≤ 100, lead days 0–365, spend finite, reliability ≤ 100, tone in `amber|green|blue|ink`) and every product row before writing; caps rows at 20; then `SupplierService.create_with_products()` → `SupplierRepository.create_with_products()` inserts supplier + all products in **one transaction** (`sp_supplier_create` then `sp_product_create` per row); any failure rolls everything back.
- `POST /suppliers/<id>/delete` → `sp_supplier_delete` (soft delete).

### 5.7 Purchase orders
- `GET /purchase-orders` builds the kanban board (cached under `purchase_orders:board`): counts per status, active suppliers, POs by status, receipts.
- `POST /purchase-orders` validates supplier exists, product exists, if the product has a supplier it must match, quantity ≥ 1, unit cost ≥ 0, ETA not in the past; `PurchaseOrderRepository.create()` → `sp_po_create` (unique `po_number` violation → friendly `POError`).
- `POST /purchase-orders/<id>/status` → `PurchaseOrderRepository.transition()` → `sp_po_transition` enforces the state machine: draft→approved/cancelled; approved→in_transit/cancelled; in_transit→received/cancelled; same status is a no-op (idempotent). Approving adds `po.quantity` to `products.on_order`; cancelling an approved/in-transit PO subtracts the unreceived remainder (and a draft cancel changes nothing); receiving posts the goods receipt and stock IN.
- `POST /purchase-orders/<id>/receive` → `POService.receive()` verifies status is `in_transit`, quantity ≤ outstanding, records `sp_goods_receipt_create` and stock movement atomically, updates PO.
- **Product filter:** the create modal's product dropdown is filled by `GET /api/products/by-supplier/<id>` after choosing a supplier (`ProductRepository.find_by_supplier`), disabled until a supplier is chosen.

### 5.8 Recording movements
- `POST /movements/new` (or `POST /api/movements`): `MovementService.record(product_id, mtype, quantity, reference, notes, user_id)` validates type ∈ {IN, OUT, ADJUSTMENT, RETURN}, quantity > 0, product exists; computes the expected new stock for a clean error message; calls `sp_movement_record` which **locks the product row** (`SELECT current_stock … FOR UPDATE`), computes `v_delta` (+ for IN/RETURN/ADJUSTMENT, − for OUT), raises `Insufficient stock: have % need %` if the result is negative, inserts the movement, and updates `products.current_stock`. `trg_validate_movement` validates references and blocks negative stock; `trg_log_movement_create` writes to `audit_log`; the `app.current_user_id` GUC is set by `get_cursor` for attribution.
- **List:** `GET /movements` uses `sp_movement_list` with validated filters/sort/pagination (sort fields whitelist `{"created_at","type","product","user","quantity"}`).

### 5.9 Monitoring reorder requirements
- `GET /reorder-alerts` and `GET /replenishment/alerts` → `ProductRepository.get_reorder_candidates()`: products with `reorder_point > 0` and `reorder_point > current_stock + on_order`; `ReplenishmentService.calculate_replenishment_qty()` returns deficit, EOQ, suggested qty (`max(EOQ, deficit)`, increased for safety stock and rounded, minimum 1).
- `POST /reorder-alerts/auto-draft` / `POST /replenishment/draft-po` → creates a draft PO for a product; `ReplenishmentService.create_draft_po_from_replenishment()` rejects: quantity ≤ 0, product missing/inactive, product with no supplier, existing draft PO for the same product.

### 5.10 EOQ calculations
- `GET /eoq-calculator` → `EOQService.get_eoq_table_cached()` (cache key `eoq:table`, TTL 600 s) over products with `demand_rate > 0 AND ordering_cost >= 0 AND holding_cost > 0`.
- `POST /api/eoq/calculate` (API route) uses `calculate_eoq(demand, ordering_cost, holding_cost)` and `calculate_reorder_point`/`days_of_cover` helpers. The formula: `EOQ = sqrt(2*D*S/H)`, returning `None` when inputs are missing/invalid.

### 5.11 Dashboard information (see 5.3) and reports
`GET /reports` accepts filter parameters (warehouse, category, date range) and reads the fact tables; `GET /warehouses` renders warehouse analytics (`sp_*` warehouse queries). Reports are cached under `reports_cache` (TTL 3600 s) and busted by product/movement/PO/supplier writes.

### 5.12 Database updates and reflected UI
Every mutation busts the relevant caches (`cache_bust_*`) and redirects (POST→redirect→GET) with a flash message; the next page load reads fresh data. Flash messages render in `base.html` (`get_flashed_messages(with_categories=true)`) inside `.flash-stack`, auto-dismissed after 6 s.

### 5.13 Logging out
`POST /auth/logout` → `logout_user()`, session token ended in `user_sessions` (`sp_session_end`), Flask session cleared, redirect to login. Because there is no remember cookie, closing the browser also ends the session.

---

# PART B — SYSTEM ARCHITECTURE AND DESIGN

## 6. Architecture Fundamentals (compare, then apply)

For each style: meaning → how it works → pros/cons → does it apply here.

| Style | Meaning | Applies to InventoryLogix? | Reason |
|---|---|---|---|
| Client–server | Clients send requests; a server processes and responds | **Yes (Implemented)** | Browser ↔ Flask server ↔ PostgreSQL |
| Monolith | One deployable application containing all modules | **Yes** | One Flask app, one Gunicorn service, one database |
| Microservices | Independently deployable services per domain, each with its own data store | **No (Proposed only)** | Single process, single DB; deployment is `gunicorn run:app --workers 1` |
| Three-tier | Presentation / application / data tiers | **Yes** | Presentation (Jinja2 + JS), application (Flask routes/services/repositories), data (PostgreSQL) |
| Layered (n-tier inside the app) | Each caller only talks to the layer below | **Yes** | routes → services → repositories → stored procedures |
| MVC | Model–View–Controller separation | **Partially** | Flask views = controllers; Jinja2 = views; repositories + procedures = model. No ORM models. |
| REST / API-based | Stateless HTTP resources with JSON, methods, status codes | **Partially / Yes for `/api/*`** | `/api/*` returns JSON envelopes and status codes; most of the UI is server-rendered HTML forms (not a pure SPA REST architecture) |
| Separation of concerns | Each module owns one responsibility | **Yes** | Validation in services, SQL in procedures, HTTP in routes |
| Modular design / loose coupling / high cohesion | Modules change independently; one module = one job | **Yes (moderately)** | Blueprints per domain; repositories per table group; services per domain. Some coupling via shared `get_cursor` and services calling repositories |
| Scalability | Handles growth with resources | **Limited** | Stateless request handling helps, but single worker + in-process cache/rate-limiter + single DB cap scale |
| Maintainability | Easy to change | **Yes** | Layers, naming conventions, 842 tests, OpenAPI contract test |
| Reliability | Continues working despite faults | **Partially** | Connection retry-once, statement/lock timeouts, pool exhaustion alert, stage-wise ETL commits; no replicas/failover |
| Availability | Fraction of time serving | **Limited** | One Render service; no HA; cold starts on free tier |
| Fault tolerance | Survives component failure | **Partially** | Rollbacks on exception, stale connection eviction, advisory-lock protection for ETL/restore; no failover DB |
| Extensibility | Easy to add features | **Yes** | New blueprint + service + repository + `sp_*` |
| Design patterns | Reusable solutions | **Yes (several)** | Application factory, Blueprint, Repository, Service layer, Decorator (`@login_required`, `@limiter.limit`, `@idempotent`, `@roles_required`), Context manager (`get_cursor`), Proxy (`UserProxy`), Cache-aside (`get_or_set`), Adapter (`UserProxy` over `RealDictRow`), Producer/consumer (`job_queue` + worker) |
| SOLID | Single responsibility, Open/closed, Liskov, Interface segregation, Dependency inversion | **Mostly** | Each class has one job (e.g. `EOQService` only EOQ); extension via new classes; but "depend on abstractions" is weak — services call concrete repository classes and `get_cursor` directly |

**Why the monolith is suitable at this scale:** one developer, one small schema, one deployment target (Render free tier), and many cross-table transactions (PO → goods receipt → movement). A monolith keeps those transactions in one database and one process, which is also what makes the in-process TTL cache and `memory://` limiter correct (single worker).

**What limitations it creates at growth:** the in-process cache and limiter are per process; adding a second worker breaks single-flight assumptions; the DB pool (20 connections) is per worker; the reports/analytics load competes with transactional traffic.

---

## 7. Complete InventoryLogix Architecture

### 7.1 Three layers (verified mapping)

**Presentation layer**
- HTML5: templates in `app/templates/` (`base.html` shared layout, `{% extends %}`, `{% block %}`, `{% include %}` for `_replenishment_po_modal.html` and `_macros/pagination.html`).
- CSS3: `app/static/css/{style,landing,ai-features}.css`, design tokens via CSS variables, theme switch via `data-theme`.
- JavaScript (vanilla): `main.js` (modal controller, duplicate-submit guard, `data-confirm`, `novalidate` validation, aria-invalid wiring), `http-client.js` (fetch retry policy GET/HEAD=2, others=0), `session-handler.js` (idle timeout prompt), `dashboard-3d.js`, `saas-animations.js`, `ai-features.js`, `auth-bg.js` (Three.js background).
- Jinja2 rendering + Chart.js / Plotly.js for charts.

**Application layer (Flask)**
- `create_app(config_name)` factory; config class chosen by `FLASK_ENV` (`development`, `production`, `testing`).
- Blueprints: `auth_bp` (`/auth`), `ui_bp` (pages), `api_bp` (`/api`), `ai_bp` (`/ai`, currently route-less), `openapi_bp` (`/api/openapi.json`), 9 admin blueprints (`/admin/...`).
- Cross-cutting hooks: `before_request` timer, `g.user_id` attribution, admin session timeout (on `/admin/*`), `after_request` static caching for `?v=` assets, slow-request logging; `context_processor` injecting `app_settings` and cached `reorder_count`.
- Extensions: `login_manager`, `csrf` (`CSRFProtect`), `limiter` (`Limiter`, default `200 per minute`, `memory://`).
- Error handling: 400/401/403/404/413/422/429/500 templates; JSON envelopes for `/api/*` on 401/413/429; fallback DB-free error page if rendering fails.

**Data layer (PostgreSQL via psycopg2)**
- `ThreadedConnectionPool` (min=max=`DB_POOL_SIZE`=20) keyed by connection params; released in `teardown_appcontext` (`close_connection`).
- `get_cursor(commit=False)` context manager: sets `app.current_user_id` GUC with `set_config(..., true)`, commits on success, rolls back on exception; `_RetryOnceCursor` retries the **first** execute once on stale-connection errors.
- libpq options at connect: `statement_timeout` 60 s, `lock_timeout` 5 s, `TimeZone=UTC`.
- 78 stored procedures (`sp_*`) + triggers (`trg_validate_movement`, `trg_log_*`) + constraints (FKs, UNIQUE, CHECK).
- Star-schema tables for analytics.

**How the three layers actually cooperate (high-impact summary).** The presentation layer knows nothing about SQL — templates receive plain dicts/lists from `render_template(...)` and print them through autoescaped Jinja expressions; the only "logic" in templates is loops, conditionals and role checks for hiding UI. The application layer is the glue: a route parses `request`, applies decorators (`@login_required` → `@write_roles_required` → `@idempotent()`), validates and orchestrates services, catches domain errors (`ProductError`, `POServiceError` are `ValueError` subclasses) and chooses the response — `redirect` + `flash` for forms, `api_response`/`api_error` for JSON. It never writes SQL itself; it calls a repository.

The data layer is where correctness lives: repositories are thin (`with get_cursor(commit=True) as cur: cur.execute("SELECT sp_…(%s)", (…,))`), and the stored procedures own the invariants that must survive concurrency — row locks (`SELECT … FOR UPDATE` in `sp_movement_record`, `sp_po_transition`), the negative-stock `RAISE`, on-order bookkeeping, goods receipt creation, and triggers that stamp `audit_log` with the `app.current_user_id` GUC set by `get_cursor`. That separation is the project's main architectural claim: change the UI without touching the invariants; change a procedure without touching the UI as long as the `sp_*` signature stays the same.

The consequence to state honestly is that the boundaries are pragmatic rather than pure: some services still build SQL strings for complex reports (they use parameterised queries and whitelists), some repositories call `get_cursor` directly rather than an injected interface, and the cache sits beside the layers as a shared module (`app/utils/cache.py`) rather than inside one. A stricter design would introduce typed repository interfaces and dependency injection, but the current boundaries are enforced by convention and tests (OpenAPI contract, frontend mitigations, service tests), which is what makes the app defensible.

### 7.2 Architecture diagram

```mermaid
flowchart LR
    subgraph Browser["Browser (Presentation)"]
        HTML["Jinja-rendered HTML"]
        JS["Vanilla JS<br/>main.js · http-client.js · session-handler.js"]
        CH["Chart.js / Plotly.js"]
        THREE["Three.js (auth-bg.js)"]
    end

    subgraph FlaskApp["Flask application (single process, Gunicorn 1 worker × 2 threads)"]
        Hooks["before/after_request hooks<br/>timer · g.user_id · admin timeout · static cache"]
        BP["Blueprints<br/>auth_bp · ui_bp · api_bp · ai_bp · openapi_bp · 9 admin"]
        Services["Services (business logic)<br/>MovementService · POService · ReplenishmentService · EOQService ..."]
        Repos["Repositories (thin DB wrappers)"]
        Sec["Security<br/>roles.py · validators.py · headers.py (CSP nonce) · dberrors.py"]
        Cache["TTLCache / CacheProxy<br/>12 named in-process caches"]
        Util["utils<br/>idempotency · helpers (EOQ) · cache"]
    end

    subgraph Data["PostgreSQL"]
        Pool["psycopg2 ThreadedConnectionPool (20)"]
        SP["78 stored procedures sp_*"]
        TR["Triggers<br/>validate + audit"]
        Tables["Operational tables<br/>products · suppliers · purchase_orders · goods_receipts · movements ..."]
        WH["Star schema<br/>dim_* · fact_*"]
    end

    Browser -- "HTTP request" --> Hooks --> BP
    BP --> Sec
    BP --> Services --> Repos --> Pool --> SP --> Tables
    SP --> TR
    Repos --> Cache
    BP --> Util
    Tables -- "ETL run_etl()" --> WH
    BP -- "HTML (Jinja2) or JSON" --> Browser
```

### 7.3 Request–response lifecycle diagram

```mermaid
sequenceDiagram
    participant B as Browser
    participant W as Werkzeug/Flask
    participant H as before_request hooks
    participant R as Route (blueprint)
    participant S as Service
    participant DB as PostgreSQL (pool → sp_*)
    participant T as Jinja2 / JSON

    B->>W: HTTP request (GET/POST /purchase-orders)
    W->>H: _start_timer, _set_current_user_id, _enforce_admin_session_timeout
    H->>R: matched url rule + decorators (login_required → write_roles_required → idempotent)
    R->>R: parse/validate request.form or JSON
    R->>S: call service with validated payload
    S->>DB: get_cursor(commit=...) → SELECT sp_xxx(%s, ...)
    DB-->>S: rows / procedure result
    S-->>R: domain result or domain error (ValueError subclass)
    alt HTML route
        R->>T: render_template(...) (autoescaped)
    else /api route
        R->>T: api_response(data) / api_error(code, message, status)
    end
    T-->>B: response (after_request: handlers, headers, CSP, slow log)
    Note over DB,S: exception → get_cursor rolls back and re-raises;<br/>route maps domain errors to flash/redirect or JSON error
```

### 7.4 Data-flow diagram (write path + read path)

```mermaid
flowchart TD
    A["Form POST /movements/new"] --> B["MovementService.record()"]
    B --> C{"type in IN/OUT/ADJUSTMENT/RETURN? qty > 0? product exists?"}
    C -- no --> E["MovementError → flash + redirect"]
    C -- yes --> D["sp_movement_record()"]
    D --> F["SELECT current_stock ... FOR UPDATE (row lock)"]
    F --> G{"v_stock + v_delta < 0 ?"}
    G -- yes --> H["RAISE 'Insufficient stock' → rollback"]
    G -- no --> I["INSERT movements; UPDATE products.current_stock"]
    I --> J["trg_log_movement_create → audit_log"]
    I --> K["COMMIT"]
    K --> L["cache_bust_movements()"]
    L --> M["Dashboard/reports recomputed on next read (or cache miss)"]

    N["GET / (dashboard)"] --> O["dashboard_cache.get_or_set('dashboard:YYYY-MM-DD')"]
    O -- hit --> P["render dashboard.html"]
    O -- miss --> Q["SQL aggregates: inventory value, reorder counts, units today, ABC, turnover, slow movers"]
    Q --> R["Python: stock_health %, ai_savings via EOQ formula"]
    R --> P
    P --> S["Chart.js draws charts in browser"]
```

### 7.5 Module interaction diagram

```mermaid
flowchart LR
    Auth["Auth + RBAC<br/>Flask-Login · roles.py"] --> All["Every route"]
    Products["Products / Inventory"] --> Movements["Movements"]
    Suppliers["Suppliers"] --> Products
    Products --> POs["Purchase Orders"]
    Suppliers --> POs
    POs --> Receipts["Goods Receipts"] --> Movements
    Movements --> Stock["products.current_stock"]
    Stock --> Reorder["Reorder alerts / Replenishment"]
    Reorder --> POs
    Products --> EOQ["EOQ service"]
    EOQ --> Dashboard["Dashboard"]
    Stock --> Dashboard
    Movements --> ETL["ETL run_etl()"] --> Facts["fact_movement_daily / fact_inventory_daily / dims"]
    Facts --> Reports["Reports & Warehouse analytics"]
    Dashboard --> Reports
```

**Step-by-step of the module interaction:**
1. A supplier is created (with at least one product) in one transaction.
2. Products reference suppliers (`products.supplier_id → suppliers.id`).
3. Movements change `products.current_stock` atomically.
4. Purchase orders belong to a supplier and a product; approving sets `on_order`; receiving creates goods receipts and IN movements (which change stock).
5. Reorder alerts read stock + on_order and can generate draft POs (supplier is read from the product).
6. EOQ reads `demand_rate`, `ordering_cost`, `holding_cost` from products.
7. The dashboard reads products/movements/POs; the ETL copies movements/products/suppliers/warehouses into facts/dims; reports read the facts.

### 7.6 Database-communication diagram

```mermaid
flowchart LR
    Req["Flask request"] --> GC["get_cursor(commit=False|True)"]
    GC --> GET["get_connection()"]
    GET --> Pool["ThreadedConnectionPool (size 20)"]
    Pool -->|getconn| Conn["psycopg2 connection<br/>RealDictCursor · UTC · statement_timeout 60s"]
    Conn --> RC["_RetryOnceCursor<br/>first execute retried once on stale connection"]
    RC --> SetCfg["SELECT set_config('app.current_user_id', %s, true)"]
    SetCfg --> SP["SELECT sp_...(%s, ...)"]
    SP --> OK{"success?"}
    OK -- yes, commit=True --> C1["conn.commit()"]
    OK -- exception --> RB["conn.rollback(); re-raise"]
    C1 --> Teardown["teardown_appcontext → close_connection(putconn)"]
    RB --> Teardown
```

### 7.7 Deployment architecture diagram

```mermaid
flowchart LR
    U["User browser"] -- HTTPS --> Render["Render web service<br/>inventory-logix (region oregon)"]
    Render --> G["Gunicorn<br/>run:app --workers 1 --threads 2 --timeout 120"]
    G --> Flask["Flask app factory + blueprints"]
    Flask --> Pool["psycopg2 pool (20 connections)"]
    Pool -- TLS (DATABASE_URL) --> PG["Render Postgres (or Supabase pooler if configured)"]
    Render -->|health check| HC["GET /api/health"]
    Render --> Logs["Access/error logs + slow request warnings"]
    Browser -.->|"static assets from Flask /static with ?v= immutable cache"| Render
```

---

## 8. Request and Response Lifecycle (detailed)

### 8.1 What happens when a URL is opened?
1. Browser sends `GET /inventory` (cookies included — Flask session cookie).
2. Werkzeug parses the WSGI environ; Flask's `Router` matches the URL against `url_map` rules (built from `@ui_bp.route("/inventory")`).
3. `before_request` hooks run in registration order: `_start_timer` (records `g._start_time`), `_set_current_user_id` (sets `g.user_id` if authenticated), `_enforce_admin_session_timeout` (only `/admin/*` for admins). Extensions also ran their own hooks (Flask-Login loads `current_user`, CSRF checks unsafe methods, Limiter decrements the rate budget).
4. Route decorators run: `@login_required` (redirect/401 if anonymous) → `@write_roles_required` (403 if role not admin/manager — only on mutating routes) → `@idempotent()` (only if an idempotency key is present).
5. The handler reads `request.args`/`request.form`, validates, calls services/repositories, and returns `render_template(...)` or `redirect(...)`.
6. `after_request`: `_cache_versioned_static` sets `Cache-Control: public, max-age=31536000, immutable` for static requests with `?v=`; `_log_slow` logs `SLOW: GET /path - 1.2s` when > 1 s; security headers are applied by `init_security_headers` (CSP nonce, nosniff, X-Frame-Options DENY, Referrer-Policy, Permissions-Policy, HSTS if secure cookies).
7. Werkzeug serializes the response to WSGI; Gunicorn sends bytes over the socket; the browser renders HTML and executes scripts whose tags carry the CSP nonce.

### 8.2 How does Flask identify the route?
Each blueprint route registers a `Rule` in `app.url_map` (method + path → endpoint `blueprint.function`). Static parts match literally, `<int:product_id>` converts to an int (a non-integer yields 404). Multiple methods on the same URL (`@ui_bp.route("/suppliers", methods=["GET"])` and another `methods=["POST"]`) map to different view functions.

### 8.3 How is the HTTP method handled?
Flask sets `request.method` and only dispatches a rule that accepts that method; otherwise `405 Method Not Allowed`. CSRF (`CSRFProtect`) automatically validates `POST/PUT/PATCH/DELETE` requests that carry a form: the hidden `csrf_token` field or the `X-CSRFToken` header must match the session token (tokens older than `WTF_CSRF_TIME_LIMIT` = 8 h are rejected).

### 8.4 What is the request object?
`flask.request` is a proxy to the current request context: `form`, `args`, `json`, `files`, `headers`, `cookies`, `method`, `path`, `remote_addr`, `user_agent`. InventoryLogix reads form values via `request.form.get/getlist` (e.g. `_supplier_product_payloads` uses `request.form.getlist("product_sku")` to group repeated rows) and JSON via `request.get_json(silent=True) or {}`.

### 8.5 How does the application validate?
- **HTML forms:** `novalidate` on the form disables browser validation; `main.js` validates and adds ARIA error states client-side for UX, but the authoritative validation is in Python services (`ProductService.validate_payload`, `SupplierService.validate_payload`, `POService.validate_payload`, `MovementService.record`, `validators.py`).
- **REST API:** services validate the JSON payload and raise domain errors (`ProductError`, `SupplierError`, `POServiceError`, `MovementError`, `ValidationError`); routes return `api_error("VALIDATION_ERROR", message, status=422)` (or `409` for duplicate SKU, `404` for missing).
- **SQL layer:** CHECK constraints and unique indexes are the final backstop (e.g. `users_role_chk`, `movements_type_chk`, unique `sku`, `uq_suppliers_name_live`).

### 8.6 How does it interact with PostgreSQL?
`with get_cursor(commit=...) as cur:` obtains a pooled connection (`get_connection`), sets the attribution GUC, executes parameterized SQL (`cur.execute("SELECT sp_product_create(%s,...)", (…,))`), fetches with `fetchone()/fetchall()` (rows are `RealDictRow`), then commits when `commit=True` or rolls back on any exception. Connections are returned in `teardown_appcontext`.

### 8.7 How is the response generated?
- HTML: `render_template(template, **context)` → Jinja2 compiles the template (cached) and renders with autoescaping.
- JSON: `api_response(data)` → `{"success": true, "data": ...}` (+ optional `message`), or `api_error(code, message, status)` → `{"success": false, "error": {"code": ..., "message": ...}}` with the HTTP status.
- Redirects: `redirect(url_for("ui.suppliers"))` (PRG pattern after form POSTs).

### 8.8 What happens when an exception occurs?
- Inside `get_cursor`: `LOGGER.exception(...)`, `conn.rollback()`, re-raise; the connection goes back to the pool clean.
- Domain errors (`ValueError` subclasses) are caught by routes: flashed and redirected (HTML) or mapped to JSON errors (API).
- Unexpected errors propagate to the 500 handler: `LOGGER.exception("Server error: %s", err)` then `errors/500.html`; if that template itself fails, a DB-free fallback page is returned. The CSP/headers are still applied by the `after_request` hook.

### 8.9 What happens when the database is unavailable?
- `psycopg2.OperationalError` on connect → the request raises (500) unless the transient stale-connection retry succeeds.
- Stale pooled connection: `_RetryOnceCursor` retries the first execute once on a fresh connection (except `QueryCanceled`).
- Pool exhausted: `psycopg2.pool.PoolError` → `_alert_pool_exhausted()` writes a deduplicated alert into `model_monitoring_alerts`, then the error is re-raised.
- Startup in production: `_ensure_database_configured()` fails fast with a clear error if no database is configured; `bootstrap_database()` raises in production if bootstrap fails.
- In-flight long queries: `statement_timeout` 60 s cancels the query (`QueryCanceled`); `lock_timeout` 5 s prevents indefinite lock waits.

### 8.10 Server-side rendering vs client-side updates
- **SSR:** every page's HTML is rendered by Jinja2 with real data embedded (KPIs, tables, chart data attributes). Advantages: works without JS, SEO-friendly landing page, one round trip; cost: full page reload per navigation.
- **Client-side dynamic:** `fetch('/api/...')` updates parts of the page (e.g. PO modal product dropdown via `/api/products/by-supplier/<id>`, notification read via `POST /api/notifications/<id>/read`, EOQ calculator via `POST /api/eoq/calculate`, dashboard counter animations). Advantages: no full reload, better UX; cost: must handle JSON errors, CSRF header, and duplicate submissions (`main.js` guard).

---

# PART C — TECHNOLOGY-WISE DEEP PREPARATION

Each section follows: fundamentals → internal working → InventoryLogix implementation → examiner traps. The general 10-part answer format for any single question is in Part L.

## 9. Python

### 9.1 Fundamentals you must be able to explain

| Topic | Key points | InventoryLogix reference |
|---|---|---|
| Interpreted vs compiled | Python source → bytecode (`.pyc`) → Python Virtual Machine; no native binary build step; compiled languages translate to machine code ahead of time | `app/` runs on CPython 3.14 in the verified environment |
| Variables & data types | Names bind to objects; `int, float, str, bool, None, list, tuple, dict, set` | `stats` dict in `_landing_stats()` |
| Mutable vs immutable | `list/dict/set` mutable; `int/str/tuple/frozenset` immutable; mutating a default argument is a classic bug | We build new lists/dicts instead of mutating shared snapshots because the TTL cache stores values **by reference** (`app/utils/cache.py` docstring) |
| Lists/tuples/sets/dicts | list=ordered growable; tuple=immutable ordered; set=unique unordered; dict=hash map | `ALLOWED_TYPES = {"IN","OUT","ADJUSTMENT","RETURN"}` (set) in `movement_service.py`; `_SUPPLIER_PRODUCT_FIELDS` tuple in `ui.py` |
| Conditions/loops | `if/elif/else`, `for`, `while`, `break/continue`, `enumerate`, `zip` | `_supplier_product_payloads`: `for index, sku in enumerate(form.getlist("product_sku"))` |
| Functions | parameters, defaults, keyword-only (`*`), `*args/**kwargs`, return values; `functools.wraps` on decorators | `@functools.wraps(fn)` inside `roles_required`, `idempotent`, `limiter` |
| Scope & namespaces | LEGB rule; global state needs care; closures capture variables by reference | `LOGGER`, `_failed_logins_lock` module-level in `auth_service.py` |
| Exceptions | `try/except/else/finally`, custom exception classes, exception chaining (`raise ... from exc`) | `ProductError(ValueError)`, `SupplierError`, `POServiceError`, `MovementError`; `raise ProductError(str(exc)) from exc` |
| Modules & packages | one file = module, folder with `__init__.py` = package; relative imports | `from ..repositories import ProductRepository` |
| OOP | class/object, `@staticmethod` / `@classmethod`, inheritance, polymorphism, encapsulation (underscore), abstraction | `ProductService` static methods; `SupplierRepository` class methods; `UserProxy(UserMixin)` |
| Decorators | higher-order function wrapping another function; used for cross-cutting concerns | `@login_required`, `@write_roles_required`, `@idempotent()`, `@limiter.limit(...)`, `@audit_action(...)` |
| Lambda | anonymous inline function | `sorted(rows, key=lambda r: ...)` in the dashboard route |
| Comprehensions | concise list/dict/set building with filter | `[w[0] for w in name.split()[:2]]` in supplier initials; `[... for ... if ...]` in cache invalidation |
| Iterators/generators | `__iter__/__next__`, `yield` produces lazily, `contextlib.contextmanager` is a generator-based helper | `get_cursor()` is a `@contextmanager` generator function yielding the cursor |
| Shallow vs deep copy | shallow copies outer container; nested objects shared; `dict(row)` makes a shallow dict | `_decorate(row)` does `row = dict(row)` so callers cannot mutate the `RealDictRow` |
| Memory management | CPython reference counting frees immediately; cyclic garbage collector handles cycles; stack (frames) vs heap (objects) | Explanation in Part F |
| GIL | one thread executes Python bytecode at a time in CPython; I/O waits release the GIL (psycopg2, sockets) | With Gunicorn 1 worker × 2 threads, threads interleave on I/O (DB calls); CPU-bound analytic loops (`ai_savings`) block the GIL briefly |
| Multithreading vs multiprocessing | threads share memory (light, GIL); processes isolated (true parallelism, heavier) | Job-queue worker is a thread (`app/worker.py`); scaling is via more processes (**Proposed**) |
| Performance | avoid N+1 queries, batch SQL, use indexes, cache, paginate, profile | `EXPLAIN` usage; indexes in `optimizations.sql`; pagination on `/inventory`; `get_or_set` caches |

### 9.2 How Python runs InventoryLogix (backend operations)

Python is the orchestration language of the whole backend. At startup `create_app()` builds the Flask instance, loads the config class for the current environment from `app/config/settings.py` (reading env vars like `SECRET_KEY`, `DATABASE_URL`, `RESEND_API_KEY`), initialises the three extensions (`csrf`, `limiter`, `login_manager`), registers 14 blueprints, hooks and error handlers, and runs `bootstrap_database()` idempotently. At request time each view function is plain Python: it reads `request.form`/`request.get_json`, applies decorators, calls a service object, and returns a response; the service layer contains the domain calculations and messages — EOQ via `math.sqrt` in `app/utils/helpers.py`, the deficit/suggested-quantity arithmetic in `ReplenishmentService`, ABC/turnover/slow-mover loops and `ai_savings` in the dashboard route, validation through `app/security/validators.py`.

Database communication is raw SQL over psycopg2: repositories open a `get_cursor(commit=...)` context, call `cur.execute("SELECT sp_...(…)", (params,))` with `%s` placeholders (RealDictCursor returns dict-like rows), and fetch with `fetchone()/fetchall()`. Errors are Python exceptions: psycopg2's `UniqueViolation`, `RaiseException`, `QueryCanceled`, `PoolError` are mapped by `app/security/dberrors.py` and the services into domain errors (`ProductError`, `SupplierError`, `POError`, `MovementError`), which the routes turn into flash messages or HTTP error codes. Python's exception chaining (`raise ProductError(str(exc)) from exc`) preserves the original cause for debugging.

Two Python details matter for correctness: the DB layer is a `@contextmanager` generator that guarantees commit/rollback and connection return, and JSON serialisation goes through `json_safe()` in `app/utils/helpers.py` because psycopg2 returns `Decimal` and `datetime` objects that `jsonify` cannot serialise natively. On the concurrency side, Python threads (Gunicorn runs one worker with two threads) interleave on I/O — psycopg2 releases the GIL while waiting for PostgreSQL — while CPU-heavy Python loops (`ai_savings`, report aggregation) block the other thread briefly; that is why expensive reads are cached and heavy reports use fact tables in SQL.

### 9.3 Practical code examples (be ready to write these on paper)

```python
# 1) EOQ (app/utils/helpers.py)
import math

def calculate_eoq(demand, ordering_cost, holding_cost):
    if not demand or not ordering_cost or not holding_cost:
        return None
    if demand <= 0 or ordering_cost < 0 or holding_cost <= 0:
        return None
    return math.sqrt((2 * demand * ordering_cost) / holding_cost)
```
Line-by-line: missing/falsy inputs return `None` (no ZeroDivisionError on `H=0`); invalid ranges return `None`; otherwise the EOQ formula. `ordering_cost == 0` is allowed (gives 0.0 → falsy → downstream treats as no EOQ).

```python
# 2) Validation with a custom exception (services pattern)
def validate_payload(payload):
    try:
        if not payload.get("name"):
            raise ValidationError("Name is required.")
        ...
    except ValidationError as exc:
        raise SupplierError(str(exc)) from exc
    return payload
```
Common mistake: `except Exception: pass` (the test suite forbids empty catch blocks in templates) or forgetting `from exc` (loses the cause chain).

```python
# 3) A decorator with role check (security/roles.py)
from functools import wraps
from flask import abort
from flask_login import current_user

def roles_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return wrapper
    return decorator

write_roles_required = roles_required("admin", "manager")
```
Common mistake: applying it *above* `@login_required` (then `current_user.role` raises AttributeError for anonymous users).

```python
# 4) Generator / context manager: connection handling (concept of get_cursor)
from contextlib import contextmanager

@contextmanager
def get_cursor(commit=False):
    conn = get_connection()
    proxy = _RetryOnceCursor(conn, commit)
    try:
        proxy.execute("SELECT set_config('app.current_user_id', %s, true)", (str(getattr(g, "user_id", "")),))
        yield proxy
        if commit:
            proxy._conn.commit()
    except Exception:
        proxy._conn.rollback()
        raise
```
Why a context manager: guarantees rollback on exception and connection return in `finally` — no leaks.

```python
# 5) Memory-efficient processing: generator over rows
def iter_products(cursor):
    for row in cursor.fetchone_iter() if hasattr(cursor, "fetchone_iter") else []:
        yield row
# In this project: lists are paginated at SQL level (sp_product_list(..., p_limit, p_offset))
```
Point to make: do not load 100,000 rows into a list; paginate in SQL (`LIMIT/OFFSET`), stream CSV exports (ExportService / streaming routes) and keep large datasets out of module globals.

### 9.4 Difficult Python scenarios (examiner style)

- **Q:** *What happens if two threads call `products_cache.get_or_set("x", producer)` at the same time?*
  **A:** `TTLCache.get_or_set` takes a per-key lock: the first thread builds the value, the second waits on the same key lock, then re-checks the cache and returns the first thread's value. This prevents a cache stampede. The lock is stored in a `WeakValueDictionary` so unused locks are garbage-collected.
- **Q:** *Why is `_failed_logins_lock` a single global lock?*
  **A:** To serialize the whole check → verify → record sequence for wrong-password attempts so concurrent attacks cannot exceed `MAX_FAILED_ATTEMPTS`. It is noted in code as a deliberate single-process trade-off.
- **Q:** *Why store `app.current_user_id` with `set_config(..., true)` instead of `SET LOCAL`?* **A:** `SET LOCAL` is for standard GUCs; custom GUCs work through `set_config(name, value, is_local)`; `true` makes it transaction-local, and the value is read by the `current_app_user_id()` function used inside audit triggers.
- **Q:** *What is the difference between `isinstance` checks used for `Decimal` in `json_safe` and duck typing?* **A:** `json_safe` explicitly converts `Decimal`/`datetime`/`date`, dicts and lists recursively; anything else is returned unchanged, which Flask's JSON provider then serialises or rejects.

---

## 10. Flask

### 10.1 Fundamentals

| Concept | Explanation | InventoryLogix |
|---|---|---|
| Web framework / microframework | Library that handles routing, request/response, sessions, templating hooks. Flask is "micro": you add extensions yourself | `Flask(__name__, template_folder="templates", static_folder="static")` in `create_app` |
| Application instance / factory | `Flask(...)` object; **application factory** = function returning an app so tests/configs can create isolated instances | `create_app(config_name)` in `app/__init__.py` |
| Routes & decorators | `@bp.route("/path", methods=[...])` registers URL rules | `@ui_bp.route("/purchase-orders", methods=["POST"])` |
| HTTP methods | GET (safe, no body change), POST (create/act), PUT (replace), PATCH (partial), DELETE | HTML forms use GET/POST; API uses GET/POST/PUT/DELETE |
| `request` | Request context proxy (`form`, `args`, `json`, `headers`, `files`) | `request.form.getlist("product_sku")` |
| `render_template()` | Renders a Jinja2 template with context | `render_template("suppliers.html", suppliers=..., warehouses=..., categories=...)` |
| `redirect()` / `url_for()` | `redirect` returns 3xx with `Location`; `url_for("endpoint", arg=...)` builds URLs from the url map (never hard-code paths) | `return redirect(url_for("ui.suppliers"))` |
| `flash()` | Stores a one-time message in the session; rendered by `get_flashed_messages` in `base.html` | `flash(f"Supplier added with {n} product(s)", "success")` |
| Sessions | Flask signs a cookie (itsdangerous) containing session data; data is client-side, only integrity-protected | `session["session_token"]`, `session["admin_last_activity"]` |
| Configuration | `app.config.from_object(ConfigClass)`; values from env vars | `get_config(name)` → `DevelopmentConfig/ProductionConfig/TestingConfig` |

### 10.2 Internal architecture

- **Werkzeug** is the WSGI toolkit Flask is built on: URL routing (`Map/Rule`), request/response objects, the dev server, the test client, password hashing utilities.
- **WSGI** is the Python standard interface between a server (Gunicorn) and an application (`app` callable). Gunicorn calls `app(environ, start_response)`.
- **Application context** (`current_app`, `g`): created per request (and manually via `with app.app_context():` in CLI/tests); `g` is a per-request namespace used for `g.user_id`, `g.db`, `g.db_pool`, `g._start_time`, `g.csp_nonce`.
- **Request context** (`request`, `session`): pushed for the duration of a request.
- **Routing**: `url_map` maps URL rules to endpoints; endpoint = `blueprint_name.view_function`. `url_for` uses the same map.
- **Request lifecycle:** WSGI → context push → `before_request` hooks → view (with decorators) → `after_request` hooks → context pop → teardown → response bytes.
- **Error handling:** exceptions are matched to `@app.errorhandler(code)`; unhandled exceptions become 500.
- **Middleware concept:** code wrapping the WSGI app around every request (in Flask: `before/after_request`, extensions, or WSGI middleware such as `ProxyFix` when `TRUST_PROXY=on`, and `Flask-Compress`).
- **Application factory + blueprints:** `create_app` keeps configuration/testability; blueprints split routes (`auth_bp`, `ui_bp`, `api_bp`, `ai_bp`, `openapi_bp`, admin blueprints).
- **Decorators:** Python-level wrappers for cross-cutting concerns; order matters (outermost runs first).

### 10.3 Flask extensions used (verified)

| Extension | Initialised where | Behaviour |
|---|---|---|
| Flask-Login | `login_manager` in `extensions.py`, `init_app` in `create_app` | `session_protection="strong"`, `login_view="auth.login"`, custom `user_loader` with session-token validation, custom `unauthorized_handler` (JSON 401 for `/api/*`, redirect otherwise) |
| Flask-WTF | `csrf = CSRFProtect()` | Validates CSRF on unsafe methods; `WTF_CSRF_ENABLED=True` in prod, disabled only in `TestingConfig`; `WTF_CSRF_TIME_LIMIT` 8 h |
| Flask-Limiter | `limiter = Limiter(key_func=get_remote_address, default_limits=["200 per minute"])` | Storage `memory://`; per-route limits: login 5/min, register 5/min, reset 5/hour, check-username/email 30/min; API routes e.g. `120 per minute` for list endpoints, `30 per minute` for writes, `60 per minute` for movements |
| Flask-Compress | `Compress(app)` in `create_app` | gzip responses |
| Flask-Migrate | in `requirements.txt` and `migrate.py` | Alembic migrations available; the primary bootstrap path is `init_schema()` applying SQL files |

### 10.4 Security in Flask (verified project protections)

- **Password hashing:** `generate_password_hash` / `check_password_hash` (Werkzeug; scrypt default in Werkzeug 3). Never plaintext; reset tokens are random `secrets.token_urlsafe(48)` and only their SHA-256 hash is stored (`auth_service.py`).
- **Sessions:** browser-session cookie only (`login_user(user)` without `remember=True`); `SESSION_COOKIE_HTTPONLY=True`, `SameSite=Lax`, `Secure=True` in production; server-side session table `user_sessions` with `session_token` checked on every request by the `user_loader`; password reset / admin revoke deactivate the session so old cookies stop authenticating.
- **CSRF:** global `CSRFProtect`; templates embed `{{ csrf_token() }}`; `fetch` calls send `X-CSRFToken`.
- **Rate limiting + lockout:** Flask-Limiter per IP; `AuthService` lockout after 5 failures in 15 minutes with Gate 1 in memory and Gate 2 in `rate_limit_state` via `pg_advisory_lock`.
- **RBAC:** `roles_required`, `write_roles_required`, `permission_required`; admin session timeout middleware (30 min sliding) for `/admin/*`.
- **Env vars:** `SECRET_KEY` is mandatory (`_require_env` raises at startup if missing); DB config via env; `.env` loaded by `python-dotenv`; no secrets in code.
- **Host header validation:** `TRUSTED_HOSTS` configured (Flask 3.1 host validation) to stop password-reset-link poisoning via forged Host headers.
- **CSP:** `app/security/headers.py` — `default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; script-src 'self' 'nonce-…'; connect-src 'self'`. Inline scripts carry `nonce="{{ csp_nonce }}"`; inline event handlers (`onclick=`) are blocked (hence the `data-confirm` pattern in `main.js`).
- **Rate limit key correctness:** `get_rate_limit_key()` returns `get_remote_address()`; when `TRUST_PROXY` is on, `ProxyFix(x_for=1, x_proto=1)` rewrites `remote_addr` to the trusted X-Forwarded-For hop *before* the limiter runs; default off so XFF is not spoofable.

### 10.5 Difficult Flask scenarios

**Q: 1,000 users send requests at the same time. What happens?**
1. Gunicorn has **1 worker, 2 threads** (verified in `render.yaml` and `run.py`). Two requests run Python code concurrently; others wait in the accept queue.
2. Each request that needs the DB borrows one connection from the pool: max **20** (`DB_POOL_SIZE`). If 20 are checked out, `pool.getconn()` raises `PoolError`; `_alert_pool_exhausted()` writes a monitoring alert and the request fails (500).
3. `statement_timeout` 60 s cancels runaway SQL; `lock_timeout` 5 s prevents indefinite row-lock waits.
4. Because the limiter is `memory://` and the cache is in-process, this single process sees all traffic; a second worker would make both per-process.
5. **How to determine real capacity:** load test (e.g. Locust/k6) against the deployed URL, measure latency percentiles and error rate at increasing concurrency. **That test has not been run** — do not quote a user number.

**Q: A route takes 30 seconds.**
- With `--timeout 120` Gunicorn kills the worker after 120 s (not 30), so a 30 s request blocks one of the two threads for 30 s; other requests queue on the second thread.
- Long-running work in this app is moved off the request path where reasonable: ETL can run in a background thread from `/monitoring` (or via the optional job queue with `JOB_QUEUE_ENABLED=1` and the `app/worker.py` consumer). The access log shows slow requests (`SLOW: METHOD /path - 1.2s` when > 1 s).
- Fix options (Proposed): queue the task (the `job_queue` table already exists), add an index, cache, or paginate.

**Q: A request fails halfway through (e.g. the 2nd product insert in a supplier create).**
- The `get_cursor(commit=True)` block rolls back on exception: the supplier insert and the first product insert are undone because they share one transaction. The route flashes a friendly error. This is verified by `tests/test_form_endpoints.py::test_supplier_create_invalid_product_creates_nothing` (duplicate SKU leaves neither supplier nor product).

**Q: The user submits the same form twice.**
- `main.js` disables the submit button after the first submit (duplicate-submit guard with a `WeakSet`), and `@idempotent()` on the POST route reserves the key (hidden `idempotency_key` field) in `idempotency_keys`; the second request either replays the stored redirect (`Idempotency-Replayed: true`) or gets `409 DUPLICATE_REQUEST_IN_PROGRESS`. Without a key, the DB constraints protect the important cases (unique SKU, unique PO number, unique supplier name) and JS guard reduces accidental double-clicks.

**Q: The session expires during an operation.**
- On the next request `user_loader` returns `None` (session token not active or session cleared) → `@login_required` redirects to `/auth/login?next=...` (HTML) or returns 401 JSON (`/api/*`), or the `session-handler.js` idle timer prompts to stay signed in.

**Q: How do you debug an HTTP 500?**
1. Check the log line `LOGGER.exception("Server error: %s", err)` (file `inventorylogix.log` plus stdout: Render logs).
2. Reproduce locally with the same request; read the Python traceback.
3. Check the DB exception type: `security/dberrors.py` maps `UniqueViolation` (SQLSTATE 23505) and `RaiseException` messages (e.g. `Invalid PO transition:`), `ForeignKeyViolation` etc.
4. Run the specific pytest case; add a regression test.

**Q: How would you scale Flask?** (Proposed, honest)
- More Gunicorn workers → move limiter storage and cache to Redis, move session storage to a shared service (or keep the client-side signed session), then add a load balancer.
- Add read replicas for reports; move ETL to a separate job runner; keep the API stateless.

**Q: How do you organise a growing Flask app?**
- `app/__init__.py` factory + `app/routes/` per domain (blueprints) + `app/services/` + `app/repositories/` + `app/utils/` + `app/security/` + `app/database/`. This is exactly the current layout.

---

## 11. Jinja2

### Fundamentals
- **Template engine**: turns a template + context into text (HTML). Flask configures Jinja2 automatically with `render_template`.
- **`{{ expr }}`** prints an expression (autoescaped); **`{% %}`** is a statement (`if`, `for`, `block`, `extends`, `include`, `set`).
- **Inheritance:** `base.html` defines `{% block content %}`, pages do `{% extends "base.html" %}`. `{% include "_replenishment_po_modal.html" %}` embeds a partial; `{% from "_macros/pagination.html" import ... %}` imports macros.
- **Filters** transform values: `{{ '{:,}'.format(stats.movements) }}` (Python format via Jinja call), `|tojson`, `|float`, `|length`, `|max`, `|default([])`, `|upper`, custom filter `dict_filter` registered in `create_app`.
- **`url_for('ui.suppliers')`** builds URLs from endpoint names; `static` endpoint links assets with `?v=` hash.
- **Flash messages:** `{% with messages = get_flashed_messages(with_categories=true) %}` rendered in `base.html` as `.flash` elements.
- **Autoescaping:** Jinja escapes `<`, `>`, `&`, `'`, `"` in `{{ }}` for `.html` templates — defends XSS. `|safe` disables it; **the project does not apply `|safe` to user data** (verified in templates).
- **Undefined variables:** by default print as empty string (`Undefined`); attribute access on undefined can raise; use `|default(...)` defensively (e.g. `selected_warehouses|default([])`).
- **Template caching:** Flask caches compiled templates (Jinja bytecode cache in memory) → restart the server to see template edits in production mode (`FLASK_ENV=production`); development mode auto-reloads.
- **SSTI:** server-side template injection occurs when user input is compiled as a template string — never call `render_template_string(user_input)`; user data is only passed as context values.
- **XSS:** keeping autoescape on, CSP nonce for inline scripts, and `textContent` rather than `innerHTML` for dynamic data (e.g. PO product options built with `document.createElement('option')` + `opt.textContent`).

### Project scenarios
- **Dashboard data → template:** the route returns `render_template("dashboard.html", **template_context)` with plain dicts/lists (`inventory_value`, `reorder_count`, `series`, `abc_data`, ...). Templates only iterate and format; heavy calculations stay in Python.
- **Inventory table:** `{% for p in products %}` rows with `p.sku`, `p.current_stock`, status badges; pagination macro.
- **Common layout reused:** `{% extends "base.html" %}`, blocks `title`, `content`; navigation role check `{% if current_user.role in ['admin','manager'] %}` hides write actions, but the server enforces roles (hiding is cosmetic).
- **Missing template variable:** renders empty; if it causes an error Jinja raises `UndefinedError` → 500 → error page. Debug by reading the traceback's template line number.
- **Avoid logic in templates:** the code keeps `{% if %}` short; calculations (EOQ, thresholds, ABC) are in Python/SQL — deliberately, so they are testable.

### Examiner trap
*"Could I put `{{ 7*7 }}` in a form field to get 49 on the page?"* → No: user input is rendered as a variable value and HTML-escaped; it is never evaluated as template source.

---

## 12. HTML5 and CSS3

### HTML5
- Structure: `<!DOCTYPE html>`, `<html lang="en" data-theme="dark">`, `<head>` meta, `<body class="...">`.
- **Semantic elements:** `<header>`, `<main>`, `<section>`, `<footer>` in `landing.html`; `<article>`, `<form>`, `<table>`, `<dialog>` roles via `role="dialog" aria-modal="true"`.
- **Forms:** `method="post"`, `action="{{ url_for(...) }}"`, hidden `csrf_token` + `idempotency_key`; inputs `type="text|number|date|hidden|email|select|textarea"` with `required`, `min`, `max`, `step`, `maxlength`, `pattern`.
  - `novalidate` on write forms is deliberate: server validation is authoritative; `main.js` implements client-side validation/ARIA wiring for those forms.
- **Tables:** inventory list, movement ledger, reports; `<thead>/<tbody>`, `.table-responsive` wrapper for horizontal scroll.
- **Data attributes:** `data-modal-open`, `data-confirm`, `data-confirm-value`, `data-target` (counter), `data-series` (chart), `data-theme`.
- **Accessibility:** `aria-label`, `aria-expanded`, `aria-controls`, `aria-modal`, `aria-live` (flash/toast), `aria-invalid`/`aria-describedby` wiring in `main.js`, focus-visible outlines.
- **DOM structure & rendering:** browser parses HTML into DOM, CSSOM, layout, paint; scripts are deferred (`main.js` uses `defer`) to avoid blocking parsing.

### CSS3
- **Selectors & specificity:** `(id, class/attr/pseudo, element)`; e.g. `#supplier-form-modal .form-grid` beats `.form-grid`; keep overrides predictable.
- **Cascade & inheritance:** later rules and higher specificity win; custom properties (`--accent`, `--surface`) inherit down the DOM — the theme system is CSS variables on `:root` and `[data-theme="dark"]`.
- **Box model:** `box-sizing: border-box` global; margin vs padding; `display` (block/inline/flex/grid/none); `position` (static/relative/absolute/fixed/sticky).
- **Flexbox:** one-dimensional rows/columns (nav bar, button rows, modal footer). **Grid:** two-dimensional (dashboard cards, bento grid, form grids).
- **Responsive design:** media queries (`@media (max-width: 980px)` collapsing bento/hero to 1 column), fluid typography `clamp()`, `minmax(0, 1fr)`.
- **Transitions & animations:** `transition` for state changes; `@keyframes` for entrance (hero title-card reveal, shot sheen); CSS scroll-driven animations (`animation-timeline: scroll(root block)`, guarded by `@supports`) for the hero exit; `@media (prefers-reduced-motion: reduce)` disables all of it.
- **Variables:** `--bg`, `--ink`, `--accent`, `--copper`, `--border`, radius scale `--radius-sm 8 / md 14 / lg 20 / full 999`.
- **Layout debugging:** DevTools box model panel, computed styles, check stacking contexts (z-index only works on positioned/flex/grid items; `backdrop-filter`/`transform` create stacking contexts and containing blocks — a real bug fixed on the landing page: `.fade-in` animation `fill-mode: both` left a transform on `<main>`, which made `position: fixed` modals anchored to the document instead of the viewport).

### Project scenarios
- **Dashboard structure:** `.kpi` card grid with status badges; charts in panels.
- **Reusable styles:** `.glass`, `.card`, `.btn`, `.panel`, `.flash` classes; design tokens avoid hard-coded colors.
- **Layout problems to mention:** the `main` stacking context vs sticky `.topbar` (modal started below the topbar with `padding-top: 91px`); `.filter-bar`/`.report-filter-row` need `position: relative; z-index: 30` so their dropdowns aren't painted under `.table-scroll`.
- **Accessibility improvements:** semantic landmarks, focus management in modals (focus trap in `main.js`), `aria-invalid` on validation failure, contrast-checked tokens, `prefers-reduced-motion`.

---

## 13. JavaScript

### Fundamentals
- `var` (function scope, hoisted), `let` (block scope, TDZ), `const` (block scope, binding immutable but object contents mutable) — modern code uses `const`/`let`.
- Data types: `string, number, boolean, null, undefined, object, array, function, symbol, bigint`; `typeof null === "object"` (history).
- Functions: declarations, expressions, arrow functions (`this` lexical), default parameters, rest/spread.
- Arrays/objects: `map, filter, reduce, forEach, find, sort`; object literals, destructuring, optional chaining, `??`.
- Scope & closures: a function remembers its lexical environment; useful for IIFEs and event handlers (`(() => { ... })()` wraps each page script).
- Hoisting: `var` and function declarations are hoisted to the top of their scope.
- DOM: `document.querySelector(All)`, `createElement`, `textContent`, `classList`, `appendChild`, attributes/dataset; event listeners; bubbling & delegation (`container.addEventListener("click", e => { if (e.target.closest(".remove-product-row")) ... })`).
- JSON: `JSON.stringify(obj)`, `JSON.parse(str)`, `response.json()` returns a Promise.

### Asynchronous JavaScript
- Sync vs async: JS is single-threaded; async work is scheduled (timers, network) and callbacks run on the **event loop**.
- **Event loop:** call stack → microtask queue (Promises, `queueMicrotask`) → macrotask queue (`setTimeout`, I/O callbacks). Microtasks run before the next macrotask.
- **Callbacks → Promises → async/await:** Promises have states pending / fulfilled / rejected; `async` functions always return a Promise; `await` pauses the async function until the promise settles.
- **Fetch API:** `fetch(url, { method, headers, body })` resolves on any HTTP response (does not reject on 4xx/5xx) → check `resp.ok` / parse JSON.
- `try...catch` with `await`; `setTimeout`/`setInterval` schedule macrotasks.

### Frontend ↔ backend communication (verified in the project)
- `http-client.js` wraps `fetch`; GET/HEAD retried twice, other methods 0 retries; `new Headers(fetchOptions.headers || {})`; session-expired responses (401) trigger the login redirect.
- CSRF: `fetch` sends `X-CSRFToken` from `<meta name="csrf-token">`.
- Example from `purchase_orders.html` (PO modal): on supplier change → `fetch('/api/products/by-supplier/' + supplierId)` → check `data.success` → rebuild `<option>`s with `textContent`.
- Response envelope: `{success, data}` or `{success:false, error:{code,message}}`; HTTP status codes 200/201/400/401/403/404/409/413/422/429/500.
- Client-side validation is UX only; server validation decides.
- Loading/error states: dropdown shows "Loading products...", then either options or "No products for this supplier" / "Error loading products".
- Chart updates: charts are created from data embedded in `data-*` attributes; Chart.js instances should be destroyed before recreating (`chart.destroy()`) to avoid memory leaks and duplicate canvases.

### Project-specific scenarios
- **Duplicate submissions:** `main.js` keeps a `WeakSet` of submitting forms; the second submit is `preventDefault`ed; server-side idempotency is the real guard.
- **Failed requests:** `catch` block shows an error state; no unhandled promise rejections (the `console.error` with an empty-body catch is banned by tests: `tests/test_frontend_mitigations.py::test_no_empty_catch_blocks_in_templates`).
- **Out-of-order async responses:** the PO modal guards by rebuilding the list synchronously per fetch; for true racing requests, use a request sequence number and ignore stale resolutions (Conceptual — not specifically implemented; mention as a known race mitigation).
- **XSS:** use `textContent`, never `innerHTML` with server data; CSP nonce blocks untrusted inline scripts.
- **Can JS connect directly to PostgreSQL?** No. PostgreSQL speaks its binary protocol on port 5432 (not HTTP); exposing credentials/DB to the browser would let anyone read everything. Browser → HTTPS → Flask → psycopg2 → PostgreSQL.
- **Why credentials must never be in frontend code:** the browser source is fully visible to any user (view-source, DevTools, network tab); a DB password in JS is effectively public.

### Practical exercises (solutions in Part J)
1. Debounce a search input.
2. Read a form and validate a number range before submit.
3. `fetch` an endpoint and render rows safely.
4. Use `Promise.all` to load two endpoints and combine data.
5. Handle a non-OK response and show an error.

---

## 14. PostgreSQL

### Fundamentals
- **DBMS vs RDBMS:** DBMS manages data; RDBMS stores data in relations (tables) with constraints and relational algebra.
- **Objects:** database → schema (`public`) → table → row → column.
- **Types used here:** `SERIAL/BIGSERIAL`, `INTEGER`, `VARCHAR`, `TEXT`, `NUMERIC(12,2)`, `BOOLEAN`, `TIMESTAMP`, `TIMESTAMPTZ`, `DATE`, `JSONB` (`idempotency_keys.response_json`).
- **Constraints:** primary key (`id`), foreign key (`movements.product_id REFERENCES products(id) ON DELETE RESTRICT`, `products.supplier_id REFERENCES suppliers(id) ON DELETE SET NULL`), unique (`users.username`/`email`, `products.sku`, `purchase_orders.po_number`, partial unique `uq_suppliers_name_live WHERE deleted_at IS NULL`), check (`movements_type_chk`, `users_role_chk`, `purchase_orders_status_chk`), default (`created_at DEFAULT NOW()`).
- **Referential integrity:** you cannot insert a movement for a nonexistent product; deleting a product with movements is restricted (soft delete is used instead).
- **Normalisation:** 1NF atomic columns; 2NF no partial dependency on a composite key; 3NF no transitive dependency. 1–3NF is the design intent for the operational tables; the warehouse facts/dims are intentionally denormalised for reading.
- **Relationships:** supplier 1—N products; product 1—N movements; supplier 1—N purchase orders; purchase order 1—N goods receipts; user 1—N user_sessions.
- **Joins:** INNER (matching rows), LEFT (all left rows + matches). Reports join `fact_movement_daily` to `dim_product` on `dp.sku = p.sku` (dim_product has no product_id/name columns; `sku` is the key).
- **Subqueries/aggregates/GROUP BY/HAVING:** `COUNT(*) FILTER (WHERE ...)`, `COALESCE(SUM(...), 0)`, `GROUP BY category ORDER BY cnt DESC`.
- **Indexes:** B-tree on FK/filter columns; partial indexes (`idx_suppliers_name_active ... WHERE deleted_at IS NULL`); `idx_movements_created_at`, `idx_movements_product_created`, etc. in `optimizations.sql`. Trade-off: faster reads, slower writes, extra storage.
- **Views / triggers / stored procedures:** the project uses **triggers** (`trg_validate_movement`, `trg_log_*`, `current_app_user_id()`) and **functions** (`sp_*`, 78 of them) rather than SQL views.
- **Transactions & ACID:** BEGIN … COMMIT/ROLLBACK. *Atomicity* (all-or-nothing), *Consistency* (constraints hold), *Isolation* (concurrent txns behave predictably), *Durability* (committed survives crash). In this app: `get_cursor(commit=True)` wraps multi-statement work (e.g. supplier + products; PO transition + receipt + movement).
- **Isolation levels:** READ UNCOMMITTED (treated as READ COMMITTED in PostgreSQL), READ COMMITTED (default), REPEATABLE READ, SERIALIZABLE. Higher isolation = fewer anomalies, more retries.
- **Locks & deadlocks:** row locks via `SELECT ... FOR UPDATE` (used in `sp_movement_record`, `sp_po_transition`); advisory locks (`pg_advisory_lock`, `pg_try_advisory_lock`) for application-level single-run control; deadlock = two transactions waiting on each other, PostgreSQL aborts one.
- **Concurrency:** snapshot isolation in READ COMMITTED means a row updated by another committed txn is re-read at statement start; the `FOR UPDATE` row lock serializes stock changes on the same product.
- **Backup & recovery:** `pg_dump`/`pg_restore` wrapper in `backup_service.py` (encrypted with Fernet, integrity hash, restore guarded by advisory lock) and `system_backups` metadata table.
- **Optimization:** `EXPLAIN` (plan estimate) / `EXPLAIN ANALYZE` (runs query, shows actual times), proper indexes, `LIMIT/OFFSET` pagination, avoiding N+1 queries, statement timeout.

### Project connection (verified)
- 36 tables; 78 `sp_*` procedures; 11 trigger functions; 4 main SQL files applied by `init_schema()`.
- `sp_movement_record`: `SELECT current_stock … FOR UPDATE` → compute delta → `RAISE EXCEPTION 'Insufficient stock: have % need %'` if negative → `INSERT movements` → `UPDATE products.current_stock`.
- `sp_po_transition`: `SELECT * FROM purchase_orders … FOR UPDATE`; idempotent if same status; else validates `draft→approved|cancelled`, `approved→in_transit|cancelled`, `in_transit→received|cancelled`; approving `on_order += quantity`; cancelling an approved/in-transit PO subtracts the unreceived remainder `GREATEST(on_order - (quantity - COALESCE(received_quantity,0)), 0)`; receiving creates the goods receipt and the IN movement.
- Warehouse: `etl.py` runs `run_etl()` (advisory lock `_ETL_LOCK_KEY`, 4 stages: dim_dates → dims (SCD2) → movement facts → inventory facts; per-stage commits; watermark only advances when the final stage commits; retries).

### Examiner traps
- *"Does PostgreSQL enforce your stock rule?"* → The movement rule is enforced inside `sp_movement_record` (server-side procedure with a row lock) and validated again by `trg_validate_movement`; application code computes messages before calling, but the DB is the authority.
- *"Where is the transaction for a supplier + products create?"* → One `get_cursor(commit=True)` block calls `sp_supplier_create` then `sp_product_create` per row; on any exception the context manager runs `rollback()`.
- *"Why soft delete?"* → Preserves history referenced by movements/audit logs (`deleted_at` column; `ON DELETE RESTRICT` on movements prevents accidental hard deletes). Views filter `deleted_at IS NULL`.

---

## 15. Psycopg2

### Fundamentals & API

| API | Purpose |
|---|---|
| `psycopg2.connect(**params)` | Opens a connection; `dsn="postgresql://..."` alternative |
| `conn.cursor()` | Creates a cursor; the app uses `RealDictCursor` so rows behave like dicts |
| `cur.execute(sql, params)` | Executes SQL with **parameters bound server-side** using `%s` placeholders (never string formatting) → SQL-injection safe |
| `cur.executemany` | Batch DML (not the main pattern here; procedures are called per row) |
| `fetchone()/fetchmany()/fetchall()` | Fetch results; iterate large results with fetchmany to bound memory |
| `conn.commit()/rollback()` | End transaction: commit on success, rollback on error |
| `conn.close()` | Releases the socket (in a pool, `putconn` instead) |
| `psycopg2.pool.ThreadedConnectionPool(minconn, maxconn, **kwargs)` | Thread-safe pool; `getconn()`/`putconn()`; raises `PoolError` when exhausted |
| Exceptions | Subclasses of `psycopg2.Error`: `OperationalError` (connection), `InterfaceError`, `UniqueViolation`, `ForeignKeyViolation`, `RaiseException`, `QueryCanceled` (statement timeout) |

### How InventoryLogix uses it (verified)
- Pool created lazily per config key in `_get_pool()` (`minconn = maxconn = DB_POOL_SIZE = 20`); `getconn()` on first use in a request, connection stored in `g.db` and returned in `teardown_appcontext` via `close_connection`.
- `get_cursor(commit)` sets `app.current_user_id` with `set_config(...)`; `_RetryOnceCursor` retries the first execute once on `InterfaceError`/`OperationalError` (not `QueryCanceled`) after evicting the stale connection.
- `libpq` options at connect: `statement_timeout=60000`, `lock_timeout=5000`, `TimeZone=UTC`, keepalives; `connect_timeout=15`.
- ETL uses `_open_conn()` with **no statement timeout** (long rebuild statements) and `TimeZone=UTC`.
- Error mapping: `security/dberrors.py` — `is_unique_violation(exc)` (SQLSTATE 23505), `is_guard_error(exc, *prefixes)` (`RaiseException` whose message starts with e.g. `Invalid PO transition:`), `db_error_message(exc)` strips `ERROR:  `.

### Project-specific Q&A
- **How does Flask talk to PostgreSQL?** Route → service → repository → `get_cursor()` → pooled connection → `cur.execute("SELECT sp_...(…)")` → result dicts.
- **Why raw SQL instead of an ORM?** The domain relies on PostgreSQL features (stored procedures with row locks, triggers, `FILTER`, JSONB, advisory locks); raw SQL keeps those explicit and avoids ORM impedance. Trade-off: more manual mapping (mitigated by repository functions).
- **Why return the connection to the pool?** The pool has 20 connections; leaking one per request exhausts it within 20 concurrent requests → `PoolError`.
- **What if a query fails?** The exception handler in `get_cursor` rolls back and re-raises; the pool receives a clean connection.
- **What if commit is not called?** The changes stay uncommitted and are rolled back when the connection is reset/returned; that is why mutation repositories use `get_cursor(commit=True)`.
- **What if the pool is exhausted?** `pool.getconn()` raises `PoolError`; `_alert_pool_exhausted()` writes a deduplicated alert to `model_monitoring_alerts`; the request fails.
- **How is SQL injection prevented?** Every SQL string uses `%s` placeholders and parameters are passed separately; sort fields come from whitelists (`{"created_at","type","product","user","quantity"}`); table/column names are never user input.
- **Difficulties:** `Decimal`/`datetime` are not JSON serialisable → `json_safe`; `RealDictCursor` rows are read-only mappings → services copy to dicts when needed; stale pooled connections → retry-once wrapper.

### Code patterns to be able to write

```python
# Parameterised query + transaction with rollback
with get_cursor(commit=True) as cur:
    cur.execute(
        "SELECT sp_product_create(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (sku, name, category, warehouse, 0, reorder_point,
         demand_rate, ordering_cost, holding_cost, unit_price, supplier_id),
    )
    new_id = cur.fetchone()["sp_product_create"]
```
Common mistakes: f-strings inside SQL (injection), forgetting `%s` tuple commas, not calling `commit=True`, burying exceptions with `except: pass`.

---

## 16. Authentication, Authorization, and Security

### Fundamentals
- **Authentication** proves *who* you are (login). **Authorization** decides *what* you may do (role/permission checks). Never conflate them.
- **Password storage:** never plaintext or reversible encryption; store a slow one-way hash with a random salt. `werkzeug.security.generate_password_hash()` (scrypt by default in Werkzeug 3) embeds the method+salt+params in the hash string; `check_password_hash(stored, candidate)` recomputes and compares.
- **Sessions & cookies:** Flask stores session data in a signed cookie (tamper-evident, not encrypted); Flask-Login stores `_user_id`/`_fresh`; `login_user(user)` sets it, `logout_user()` clears it; `SESSION_COOKIE_HTTPONLY` (JS cannot read), `SameSite=Lax` (mitigates CSRF from other sites), `Secure` (HTTPS only in prod).
- **Flask-Login internals:** `LoginManager`; `user_loader` turns an id from the session into a user object; `current_user` proxy; `@login_required`; `session_protection="strong"` detects session identifier changes; `unauthorized_handler` decides the unauthenticated response.
- **RBAC:** roles and permissions; least privilege; server-side checks.
- **CSRF:** a malicious third-party page submits a form to your site with the victim's cookies; synchronizer-token defence: random token bound to the session must appear in the form/header. Flask-WTF `CSRFProtect` enforces it globally on unsafe methods; token time limit 8 h.
- **SQL injection:** user input concatenated into SQL changes the query's meaning. Parameterized queries (`%s`) send SQL and values separately; the DB never parses the value as code.
- **XSS:** attacker-controlled script runs in the victim's browser. Defences: Jinja autoescaping, `textContent` instead of `innerHTML`, CSP (`script-src 'self' 'nonce-…'`).
- **SSTI:** template syntax injected into templates (`render_template_string(user_input)`) → never used with user input.
- **IDOR:** accessing another object by changing an id (`/products/123/edit`). Defence: authenticate, authorize per object, and scope queries to permitted data. *(In this single-tenant app, any manager may edit any product; the project relies on roles rather than per-object ownership. Mention this honestly.)*
- **Session hijacking:** stolen cookie reuse. Defences: HttpOnly/Secure/SameSite cookies, short admin timeout, server-side active session check (`session_token` + `user_sessions`), password-reset invalidates sessions, HTTPS/HSTS.
- **HTTPS:** TLS in transit; Render terminates TLS; `SESSION_COOKIE_SECURE` default true in production → `Strict-Transport-Security` header added.
- **Secure configuration:** env vars, fail-fast on missing `SECRET_KEY`, no secrets in repo, `.env` outside git.
- **Rate limiting & brute force:** per-IP limits (Flask-Limiter) + per-account lockout persisted in DB (5 failures → 15 min).
- **Input validation / output escaping:** validators (`app/security/validators.py`), service validation, DB constraints; autoescape + CSP on output.

### Project scenarios (verified answers)

**Unauthenticated user accesses a protected route** → `@login_required` triggers `unauthorized_handler`: for `/api/*` returns `401 {"success": false, "error": {"code": "UNAUTHORIZED", ...}}`; for HTML redirects to `/auth/login?next=...`.

**User manually changes an admin URL** → the route is protected by `@login_required` (+ `@roles_required("admin")` / `@write_roles_required` on admin actions); role checks run server-side and `abort(403)` renders `errors/403.html`. Admin routes additionally enforce the 30-minute admin session timeout (`_enforce_admin_session_timeout`).

**Why is hiding a button insufficient?** Because the HTML/JS is client-controlled; anyone can call the endpoint directly (curl, DevTools). The server must enforce the same rule.

**User changes a product id in a request** → `ProductRepository.find(id)` returns nothing → route returns 404 / `api_error("PRODUCT_NOT_FOUND", ..., 404)`; mutations re-check existence and validation. (IDOR caveat: no per-row ownership model.)

**How is SQL injection prevented?** Parameterised `%s` queries everywhere; the only dynamic SQL fragments come from whitelisted values (`valid_sort_fields`, `sort_order in ('asc','desc')`).

**How does CSRF protection work here?** Flask-WTF intercepts POST/PUT/PATCH/DELETE; the submitted `csrf_token` (form field or `X-CSRFToken` header) must match the session token; otherwise 400 `CSRFError` → error page. `GET` requests must not mutate state (PRG pattern: POST → redirect → GET).

**Repeated login attempts** → first 5/min from an IP hit Flask-Limiter (`429 RATE_LIMITED`); after 5 failed attempts for the same account, the lockout gate raises `AuthError` with remaining minutes (15-minute window), recorded in `rate_limit_state` with an advisory lock to avoid races.

### Verified project protections vs additional recommendations

**Implemented:** password hashing (Werkzeug), no remember cookie, server-side session activity check, CSRF, per-IP rate limits, DB-backed per-account lockout, RBAC + admin session timeout, CSP nonce, security headers, host allowlist, secure cookie flags, idempotency, audit log with trigger attribution, parameterised SQL, Jinja autoescaping, trusted-proxy opt-in.
**Proposed (do not claim):** MFA/2FA, password strength beyond the validator rules, session rotation on privilege change, per-object authorization (IDOR hardening), stricter CSP without `'unsafe-inline'` styles, secrets manager, WAF, dependency scanning in CI, hash-chained audit log, login notification emails for every success.

---

# PART D — DATABASE AND BUSINESS LOGIC

## 17. Inventory Management

### Concepts
- **SKU:** unique stock-keeping identifier (`products.sku`, unique; validated by `validate_sku`: 2–50 chars `A-Z 0-9 - _`, uppercased).
- **Stock on hand:** `products.current_stock` (integer, never negative — guarded by `sp_movement_record`).
- **Available stock:** stock you can promise after reservations; this project has no reservation table, so available ≈ on hand. *On order* (`products.on_order`) is stock already ordered and tracked separately for reorder decisions.
- **Physical vs system stock:** physical = what is on the shelf; system = what the database says. They diverge through unrecorded movements or counting errors; the Movement module plus audit trail is how you reconcile them (ADJUSTMENT movement type).
- **Minimum stock / maximum stock:** policy limits; the project stores **reorder point** (`products.reorder_point`) and optional safety stock in the replenishment calculation, not min/max columns.
- **Reorder level (reorder point):** the stock level that triggers replenishment. In this app reorder alerts fire when `current_stock <= reorder_point AND on_order <= 0`, or in the repository query `reorder_point > current_stock + on_order` (deficit > 0).
- **Safety stock:** buffer demand during lead time — used in `calculate_replenishment_qty` (optional) and `calculate_reorder_point(avg_daily_demand, lead_days, safety_stock)` helper.
- **Stock-in / stock-out / adjustment:** movement types `IN`, `OUT`, `ADJUSTMENT`, `RETURN` (`movements_type_chk`, `ALLOWED_TYPES`).
- **CRUD, validation, duplicate products, negative stock, lifecycle (create → active → soft delete), consistency, audit trail:** see below.

### Verified rules
- **Movement recording:** `MovementService.record()` requires product exists, type in allowed set, quantity positive integer, no negative outcome. `sp_movement_record` locks the row `FOR UPDATE`, computes delta, raises `Insufficient stock` when negative, inserts `movements`, updates `products.current_stock` in one transaction. Trigger `trg_validate_movement` validates product FK + type + negative guard; `trg_log_movement_create` writes `audit_log`.
- **Product create/update:** `ProductService.validate_payload()` — SKU pattern; name 2–150; category ≤ 80 or None; warehouse required ≤ 80; unit price > 0, finite, ≤ NUMERIC(12,2) ceiling; reorder point integer ≥ 0; current stock only on create; EOQ trio all-or-none. Update cannot set `current_stock` directly (DB-021 comment).
- **Duplicate products:** DB unique on SKU (live index; soft-deleted SKU reusable? The unique index is `products_sku_live_key`/live-index convention: SKU is reusable after soft delete). `ProductRepository.find_by_sku` pre-check, unique violation mapped to `ProductError("SKU already exists.")`.
- **Audit trail:** `audit_log` table + `sp_audit_record`, `sp_audit_recent`, `sp_audit_count_last_hours`; triggers log product/supplier/movement/PO changes; attribution via `app.current_user_id` GUC.

### Practical scenarios
1. **Incorrect quantity entered (e.g. OUT 500 when 30 available):** rejected with `Stock-out would create a negative balance.` before SQL; if it reaches SQL, `sp_movement_record` raises `Insufficient stock: have 30, need 500`; transaction rolls back; the movement is not recorded and stock unchanged.
2. **Simultaneous updates (two workers sell the last unit):** both call `sp_movement_record`; the first locks the product row (`FOR UPDATE`) and commits stock 0; the second waits (lock timeout 5 s), then re-reads the row and sees 0 → raises `Insufficient stock`. No oversell. This is pessimistic locking via the procedure.
3. **Missing record:** `MovementError("Product not found.")` / `sp_` raises invalid product_id → rollback; HTML flash, API 404/422.
4. **Stock discrepancy:** record an `ADJUSTMENT` movement (positive adds, negative subtracts because ADJUSTMENT is treated with `+quantity` and must keep the balance ≥ 0; to reduce, the adjustment quantity is still positive-increase in code — **careful:** in `sp_movement_record`, IN/RETURN/ADJUSTMENT add `p_quantity` and OUT subtracts; a negative adjustment is therefore not expressible through the UI's positive quantity rule — mention that a stock *decrease* is recorded as an `OUT` with a reference such as "stock count" or ADJUSTMENT is only additive in this implementation. `MovementService.record` rejects quantity ≤ 0).
5. **Product lifecycle:** create (stock 0 or initial) → movements change stock → edit metadata (cannot edit stock) → soft delete (`deleted_at`) hides from lists/orderables while preserving history.

---

## 18. Supplier Management

- **Supplier records:** `suppliers` (name, initials, location, lead_days, spend_amount, reliability, tone, created_at, deleted_at).
- **Supplier ↔ product relationship:** `products.supplier_id REFERENCES suppliers(id) ON DELETE SET NULL`. In the UI, creating a supplier requires ≥ 1 product row; products are inserted in the same transaction (`SupplierRepository.create_with_products`).
- **Supplier reliability:** stored `reliability` numeric (0–100, validated ≤ 100), displayed on supplier cards; *not* computed from delivery data (Conceptual/Proposed to derive it from late receipts).
- **Supplier evaluation:** lead days + reliability shown; no scoring formula implemented.
- **Duplicate suppliers:** active names unique case-insensitively via app pre-check (`SupplierRepository.name_exists`: `LOWER(BTRIM(name))`) + DB partial unique index `uq_suppliers_name_live` (exact match). A case-variant race between check and insert is possible (documented residual risk).
- **Inactive/soft-deleted suppliers:** `deleted_at`; `sp_supplier_list_all` and `sp_supplier_find` filter `deleted_at IS NULL`; the PO board supplier dropdown excludes deleted suppliers.
- **Historical records:** soft delete keeps old POs' supplier references valid.
- **Supplier change:** update via `sp_supplier_update` exists in the service layer (no supplier-edit route is exposed in the UI; `/suppliers` only has create + delete).
- **Referential integrity:** PO requires an existing supplier; deleting a supplier soft-deletes (no hard DB delete) so historical PO rows stay.

**Scenario:** *Two managers create "Acme Traders" and "acme traders" at the same time.* Both pass the app pre-check; both inserts run; the exact-match unique index does not stop case variants → both rows can exist in that rare race. Honest answer: the case-insensitive uniqueness is enforced in the application check; a DB `UNIQUE (LOWER(name)) WHERE deleted_at IS NULL` index would close the race (**Proposed**).

---

## 19. Purchase Order Management

- **Purchase order vs requisition:** a requisition is an internal request; a PO is the order sent to a supplier. This project implements POs only (drafts can be generated from reorder alerts/replenishment as a lightweight requisition substitute).
- **Lifecycle (verified state machine in `sp_po_transition`):**

```mermaid
stateDiagram-v2
    [*] --> draft
    draft --> approved : on_order += quantity
    draft --> cancelled
    approved --> in_transit
    approved --> cancelled : on_order -= unreceived remainder
    in_transit --> received : goods receipt + IN movement
    in_transit --> cancelled : on_order -= unreceived remainder
    draft --> draft : idempotent re-apply
```

- **Supplier association:** `purchase_orders.supplier_id` required; the create form offers suppliers and filters products by the chosen supplier (`GET /api/products/by-supplier/<id>`); the server rejects a product that belongs to another supplier.
- **Order items:** one product per PO (`product_id`, `quantity`, `unit_cost`) — single-line POs (not multi-line orders).
- **Quantity validation:** integer ≥ 1 at create; receive quantity ≤ outstanding (`quantity - received_quantity`), verified in `POService.receive`.
- **Total order value:** derivable as `quantity * unit_cost` (no stored total column; computed/displayed as needed).
- **Status management:** whitelisted at create (`draft`/`approved`; anything else becomes `draft` in the UI route), transitions only through `sp_po_transition`.
- **Duplicate submissions:** `main.js` submit guard + `@idempotent()` + unique `po_number` (unique violation → `POError("PO number … already exists.")`); a duplicate draft PO per product is blocked in replenishment (`Draft PO already exists for product {id}`).
- **Partial fulfillment:** `received_quantity` accumulates; `outstanding = quantity - received_quantity`; receiving more than outstanding is rejected (`Receive quantity X exceeds outstanding Y.`).
- **Cancellation:** draft→cancelled does not touch on_order; approved/in_transit→cancelled subtracts `quantity - received_quantity` (partial receipts handled).
- **Transactions:** receiving runs in one transaction: PO status/quantities, `goods_receipts` row (`sp_goods_receipt_create`), IN movement (`sp_movement_record`) — all-or-nothing.
- **Audit history:** `trg_log_po_change` writes PO changes to `audit_log`; receipt history is listed on the PO board (`sp_goods_receipt_list`).

**Scenario:** *Two managers click Approve on the same PO concurrently.* Both call `sp_po_transition`; it locks the PO row `FOR UPDATE`; the first sets `approved` and `on_order += qty`; the second sees `status = approved` and `p_new_status = approved` → early `RETURN` (idempotent no-op). `on_order` is not double-counted.

**Scenario:** *Receive 12 when outstanding is 10.* `POService.receive` rejects before SQL; API returns 422.

---

## 20. Inventory Movement

- **Stock-in:** `IN` (also `RETURN`); **stock-out:** `OUT`; **adjustment:** `ADJUSTMENT` (adds quantity in this implementation; it cannot subtract because quantity must be positive — use OUT for decreases).
- **Movement history:** `movements` (product_id, type, quantity, reference, notes, user_id, created_at, deleted_at) listed in `/movements` (`sp_movement_list`) and per-product (`sp_movement_recent_for_product`, `sp_movement_daily_for_product`).
- **Net stock movement:** `VALUE(out)` vs `VALUE(in)`; dashboard computes units today = `SUM(quantity)` for today; reports use `fact_movement_daily` (in/out quantities per product/warehouse/date).
- **Audit trail:** `audit_log` via `trg_log_movement_create`/`trg_log_movement_soft_delete`.
- **Reversals:** soft delete of a movement exists (`sp_movement_soft_delete`, `trg_log_movement_soft_delete`); there is no dedicated "reverse" transaction type — a correction is another movement.
- **Duplicate movements:** no unique constraint on movements; the UI/API idempotency key protects retried submits; otherwise duplicates are possible and must be corrected with an opposite movement.
- **Simultaneous stock updates:** serialized per product by `SELECT … FOR UPDATE` inside `sp_movement_record`; lock wait capped at `lock_timeout = 5s`.
- **Consistency between history and stock:** both are written in the same transaction; `products.current_stock` is updated only there (and directly in `sp_product_set_stock`, an admin/utility procedure not exposed in UI).

**Scenario:** *The app crashes after inserting the movement but before updating stock.* Impossible in this design: both statements are inside one procedure call and one transaction; either both commit or neither does (ACID atomicity).

**Scenario:** *A movement is inserted for a soft-deleted product.* `sp_movement_record` selects `WHERE id = p_product_id AND deleted_at IS NULL` → not found → `RAISE EXCEPTION 'Invalid product_id %: product does not exist'`.

---

## 21. Reorder Management

- **Reorder point:** column on `products` (integer ≥ 0). **Lead time:** `suppliers.lead_days` (used as data; `calculate_reorder_point(avg_daily_demand, lead_days, safety_stock)` helper exists, not automatic). **Safety stock:** optional parameter in replenishment. **Demand:** `products.demand_rate` (annual); **days of cover** = `stock * 365 / annual_demand` (`days_of_cover`).
- **Replenishment algorithm (verified in `ReplenishmentService.calculate_replenishment_qty`):**
  1. `deficit = max(0, reorder_point - (current_stock + on_order))`
  2. if `deficit <= 0` → `None`
  3. `eoq = calculate_eoq(demand_rate, ordering_cost, holding_cost)`
  4. `suggested_qty = max(eoq, deficit)` (if EOQ missing → deficit; safety stock adjusts; rounded; minimum 1)
- **Minimum stock vs reorder level:** the project's trigger is the reorder point; there is no separate minimum-stock column.
- **Manual vs automatic reordering:** *manual* = user creates a PO; *automatic* = `POST /reorder-alerts/auto-draft` and `POST /replenishment/draft-po` create **draft** POs (never auto-approve); manager approves.
- **Reorder alerts:** `/reorder-alerts` (card list) and `/replenishment/alerts` (table with deficit/EOQ/suggested qty, filters). Candidate SQL (`ProductRepository.get_reorder_candidates`): `p.deleted_at IS NULL AND p.reorder_point > 0 AND p.reorder_point > (COALESCE(p.current_stock,0) + COALESCE(p.on_order,0))`.
- **Supplier delays:** `lead_days` and `reliability` are stored; alert text uses days-of-cover; no automated delay penalty logic.
- **Demand changes:** `demand_rate` is a stored annual rate; EOQ recomputes on every calculation; no automatic learning from history (**Proposed**).
- **Duplicate alerts:** an alert is computed on read (it is a query, not stored rows), so "duplicate alerts" cannot accumulate; the system alert table (`model_monitoring_alerts`) is for infrastructure alerts and is deduplicated per `(sku, model_name, alert_type)` until resolved.

**Scenario:** *A product has reorder_point 31, stock 16, on_order 0, D=41, S=769.25, H=1680.15.* deficit = 15; EOQ = sqrt(2·41·769.25/1680.15) = sqrt(37.54) ≈ 6.13 → **suggested = max(6.13, 15) = 15** (rounding to 6 only for EOQ is irrelevant since deficit wins). If EOQ were 24, suggested = 24.

---

## 22. Economic Order Quantity (EOQ)

- **Formula:** `EOQ = sqrt(2·D·S / H)` — D annual demand (units/yr), S ordering cost per order (₹), H annual holding cost per unit (₹/unit/yr).
- **Why it works:** annual ordering cost = `(D/Q)·S` (falls as Q grows); annual holding cost = `(Q/2)·H` (rises as Q grows); the sum is minimised at the derivative zero → `Q* = sqrt(2DS/H)`.
- **Implementation (`app/utils/helpers.py`):** returns `None` when any input is falsy, D ≤ 0, S < 0, or H ≤ 0; else `math.sqrt((2 * demand * ordering_cost) / holding_cost)`.
- **Total cost:** `calculate_total_cost(D, S, H, Q) = (D/Q)·S + (Q/2)·H`.
- **Rounding:** `EOQService` computes the float, returns `round(eoq)` for display; the calculator UI shows integer units.
- **Input validation:** `validate_positive_number` (finite, non-negative, ≤ NUMERIC(12,2) ceiling); EOQ trio all-or-none in the product form (`demand_rate`, `ordering_cost`, `holding_cost` must be filled together).
- **Worked example:** D = 1,000/yr, S = ₹500, H = ₹10 → Q* = sqrt(2·1000·500/10) = sqrt(100,000) ≈ **316 units**; orders/year = 1000/316 ≈ 3.16; ordering cost = 3.16×500 = ₹1,580; holding = 158×10 = ₹1,580 (equal at the optimum ✓); total ≈ ₹3,162.
- **Sensitivity:** Q* ∝ √D, √S, and 1/√H. Doubling D multiplies Q* by √2 ≈ 1.414; halving H multiplies Q* by √2.
- **Model assumptions:** constant deterministic demand, instant replenishment (no lead-time stockout modelled in the formula), constant unit price (no quantity discounts), unlimited storage, fixed ordering cost.
- **Limitations:** demand uncertainty, lead-time variability, discounts, capacity, perishables, minimum order quantities. `calculate_reorder_point(avg_daily_demand, lead_days, safety_stock)` handles timing separately.
- **EOQ vs reorder point:** EOQ answers **how much** to order; reorder point answers **when** to order (when stock falls to that level). They are complementary; the replenishment suggestion uses `max(EOQ, deficit)`.
- **Sensitivity surface:** `EOQService.sensitivity_surface(demand, ordering_cost, holding_cost)` builds a 5×4 grid varying D by (0.5, 0.75, 1, 1.25, 1.5) and S by (0.5, 1, 1.5, 2) and computes total cost per cell; used by the EOQ calculator UI (the old `/ai/eoq/sensitivity` route was removed).

**Examiner trap:** *"What if H = 0?"* → `calculate_eoq` returns `None` (guard `holding_cost <= 0`), avoiding division by zero. *"What if S = 0?"* → the falsy check returns `None` too.

---

## 23. Cross-Module Integration

```mermaid
flowchart TD
    Supplier["Supplier<br/>(suppliers, active unique name)"] -->|supplier_id FK| Product["Product / SKU<br/>(products, reorder_point, demand/order/holding costs)"]
    Product -->|product_id FK| Movement["Movement IN/OUT/ADJUSTMENT/RETURN<br/>(sp_movement_record, row lock)"]
    Movement --> Stock["products.current_stock"]
    Product -->|product_id FK| PO["Purchase Order<br/>(draft→approved→in_transit→received/cancelled)"]
    Supplier -->|supplier_id FK| PO
    PO -->|approved: on_order += qty| OnOrder["products.on_order"]
    PO -->|received: sp_goods_receipt_create| Receipt["Goods Receipt"]
    Receipt --> Movement
    Stock --> Reorder["Reorder alerts / Replenishment<br/>deficit = ROP - (stock + on_order)"]
    OnOrder --> Reorder
    Reorder -->|draft PO| PO
    Product --> EOQ["EOQ service<br/>sqrt(2DS/H)"]
    EOQ --> Reorder
    EOQ --> Dashboard["Dashboard<br/>inventory value · reorder risk · units today · health · savings · ABC · turnover · slow movers"]
    Stock --> Dashboard
    Movement --> ETL["ETL run_etl()"] --> Facts["fact_movement_daily · fact_inventory_daily · dims (SCD2)"]
    Facts --> Reports["Reports & Warehouse analytics"]
    Auth["Auth + RBAC (Flask-Login, roles)"] -.->|gates every route| Product
    Auth -.-> PO
    Auth -.-> Reports
    All["All modules"] --> DB[("PostgreSQL<br/>pool · transactions · procedures · triggers")]
```

**Step-by-step:**
1. Auth/RBAC guards every request and sets `g.user_id` for audit attribution.
2. A supplier exists before its products (optional FK on products; the supplier-create form creates both in one transaction).
3. Movements are the only ordinary path that changes `current_stock`; they write audit rows through triggers.
4. POs move `on_order` when approved (and release it on cancellation/receipt); receiving creates a goods receipt and an IN movement, which changes stock through the movement procedure.
5. Reorder logic reads `current_stock`, `on_order`, and `reorder_point`; it uses EOQ for quantity; it can create a draft PO that points back to the supplier stored on the product.
6. The dashboard aggregates products + movements (+ EOQ computation); ETL copies data into fact/dim tables; reports read facts; caches are busted by writes so the next read is fresh.

**Cross-module integration in practice (the paragraph the examiner is waiting for).** The modules are not independent screens — they share one transactional spine through the `products` row. Supplier records define who can supply a product (`products.supplier_id`); products carry the reorder point and the EOQ inputs (demand, ordering, holding cost); movements are the only ordinary writer of `current_stock` and always run under the row lock inside `sp_movement_record`; purchase orders are the bridge between intent and stock: approving a PO adds to `on_order` (so reorder logic sees committed supply), receiving it creates a `goods_receipts` row and an IN movement through the same movement procedure, so stock, on_order, receipts and audit all stay consistent in one database transaction. Reorder/replenishment reads the three fields together (`current_stock`, `on_order`, `reorder_point`), uses the EOQ service for quantity, and can create a draft PO that references the supplier stored on the product — closing the loop from detection to action.

Above that, read-side modules consume the same data: the dashboard recomputes KPIs from products/movements and the EOQ formula, the ETL copies movements/products/suppliers/warehouses into the star schema (`fact_movement_daily`, `fact_inventory_daily`, SCD2 dimensions) and reports/warehouse analytics read those facts, while the cache layer (`products_cache`, `dashboard_cache`, `reports_cache`, `aoq_cache`, `replenishment_*`, `api_cache`) is busted by every write through the `cache_bust_*` helpers so no read module shows stale data. Auth/RBAC crosses all of them: every route is guarded, `g.user_id` is set before the view and passed into the database through `set_config('app.current_user_id', …, true)`, which is what lets the audit triggers attribute movement, product, supplier and PO changes to the right user. If the examiner asks "show me a change that crosses three modules", the answer is: receive a PO → status changes (PO module) → `sp_movement_record` IN movement (movement module) → `current_stock` and reorder alerts change (inventory/reorder) → `cache_bust_movements`/`cache_bust_purchase_orders` (cache) → dashboard and reports recompute.

---

# PART E — DATA VISUALIZATION AND ANALYTICS

## 24. Dashboard and Visualization

- **Dashboard:** single view summarising KPIs and charts. **KPI:** a headline metric compared to a target/previous period. **Data visualisation:** encoding numbers as position/length/colour so patterns are visible.
- **Chart.js** (canvas, `chart.umd.min.js` + `chartjs-plugin-datalabels.min.js`): used for dashboard/warehouse/report charts (bar, line, doughnut where applicable).
- **Plotly.js** (`plotly-2.27.0.min.js`, lazy-loaded only on pages that use it — dashboard and EOQ): interactive charts/surfaces.
- **Charts explained in general:** bar (category comparison), line (trend over time), pie/doughnut (composition; use with few categories), Pareto (sorted bars + cumulative line), ABC analysis (Pareto classification: A = top ~70% value, B next, C rest — the dashboard ranks SKUs by inventory value and assigns classes; verified: `abc_data` computed in dashboard route), inventory turnover (`COGS / average inventory` by category in the dashboard route), slow-moving inventory (longest time sitting in inventory — SQL using last movement date), top-selling products (SQL `ORDER BY units DESC LIMIT 10`), stock movement (units in/out over time).
- **Data pipeline for every chart:** PostgreSQL aggregate/detail query → Python list/dicts → Jinja2 renders data into `data-*` / inline JSON with CSP nonce → JS creates the Chart.js/Plotly chart. E.g. the dashboard 12-month series and the reports fact queries (cached in `reports_cache`).
- **Data transformation:** `json_safe()` converts `Decimal`/`date`/`datetime`; `COALESCE` avoids NULLs; `[v or 0 for v in series]`; empty states are handled ("No movement data yet").
- **Null values:** SQL `COALESCE(..., 0)`; Python `float(row["x"] or 0)`; charts receive zeros rather than NaN.
- **Aggregation/filtering:** SQL `GROUP BY`, `FILTER (WHERE ...)`, date ranges; filters passed as query params and validated (`warehouse`, `category`, date from/to).
- **Chart updates & memory:** Chart.js keeps a registry; recreating on the same canvas without `chart.destroy()` leaks listeners/instances. Rule: keep one chart instance per canvas, `destroy()` before re-create, and avoid re-rendering all charts on every interaction. The project renders charts once per page load from server data (no live polling), so the leak risk is low; any future auto-refresh must call `destroy()`.
- **Visualization performance:** aggregate in SQL, cache heavy reports (`reports_cache`, 1 h), lazy-load Plotly, limit data points, draw on canvas rather than DOM.

**Verified dashboard KPIs (do not invent others):**
`total_skus`; `inventory_value = SUM(current_stock * unit_price)`; `reorder_count` (reorder point risk with critical/warning split by thresholds); `units_today`; `daily_avg_units` over the prior 30 days; delta %; inventory value delta vs last month; `stock_health %`; `ai_savings` (EOQ vs monthly-ordering baseline, computed in Python); category mix; top demand (10); ABC analysis; turnover by category; slow movers; open POs; plus lists (reorder queue, suppliers, etc.).

---

## 25. Data Analytics and Proposed Intelligent Features

- **Descriptive analytics:** what happened (dashboards, facts) — **Implemented**.
- **Diagnostic analytics:** why it happened (drill-downs, audit trails, movement history) — **Partially implemented** (data exists; no automated root-cause engine).
- **Predictive analytics:** what will happen (forecasting) — **Proposed**.
- **Prescriptive analytics:** what to do (EOQ, reorder suggestions) — **Partially implemented** (rule/formula-based, not ML).
- **Pandas / NumPy:** `pandas` is in requirements and used by `dataset_service.py` (DataCo dataset loader used by seeding); NumPy is not a direct dependency (math is used for EOQ). **Implemented for dataset loading only.**
- **Time-series data:** the warehouse `fact_movement_daily` is a daily time series per product/warehouse; `fact_inventory_daily` tracks daily stock.
- **ARIMA / Prophet (Proposed):** fit a model per SKU on daily/monthly demand; produce a forecast horizon (e.g. next 4 weeks); compare with actuals; choose per-SKU best model. Evaluation metrics: **MAE** (mean absolute error), **MSE** (mean squared error), **RMSE** (root MSE, same units as data), **MAPE** (mean absolute percentage error — careful with zero demand).
- **How forecasting would integrate (Proposed):** a scheduled job reads `fact_movement_daily`, fits, writes forecasts to a new table `demand_forecast(sku, horizon_date, qty, model, mae)`, and the reorder logic consumes forecast demand instead of the static `demand_rate`. It would be a new service + job-queue job, not a change to the movement procedure.
- **Anomaly detection (Proposed):** **Isolation Forest** (tree-based outlier score on features like daily quantity, frequency, type mix), **Z-score** (`|x − μ| / σ > 3`), **Statistical Process Control** control charts (mean ± 3σ with rules for runs/trends). Integration: a job scans `fact_movement_daily`, writes candidate anomalies into `model_monitoring_alerts` (which already exists for system alerts with dedup), visible on `/monitoring`.
- **Clear status statement for the examiner:** *"Forecasting and anomaly detection are not implemented; the repo has no Prophet/ARIMA/Isolation Forest/SPC code. What exists is rule-based optimization (EOQ, reorder point, ABC) and the fact tables that a future forecasting service would consume."*

---

# PART F — MEMORY MANAGEMENT, CACHING, AND PERFORMANCE

## 26. Memory Management

### Concepts
- **Stack vs heap:** each thread has a stack (function frames, local names); objects live on the heap. In CPython the interpreter uses its own allocator (pymalloc arenas) on top of the OS heap.
- **Reference counting:** every object has a refcount; when it reaches zero it is freed immediately (deterministic destruction in CPython).
- **Garbage collection:** cyclic references (A→B→A) keep refcounts > 0; CPython's `gc` module finds and collects cycles in generations.
- **Memory leaks (Python):** long-lived containers holding references (module-level lists/dicts), caches without limits, closures capturing big objects, unclosed DB cursors/connections, threads that never exit.
- **Python memory management here:** module-level caches are **bounded** (`max_entries` + LRU eviction in `TTLCache`); flush messages are bounded; pagination bounds list sizes.
- **JavaScript memory:** objects reachable from roots (global object, DOM, closures) stay alive; DOM nodes removed without listeners removal, detached timers/intervals, Chart.js instances not destroyed, and stale event handlers are classic leaks. **Browser heap** is managed by the JS engine GC.
- **DOM memory:** every DOM node is a JS object; large tables built in the browser cost memory — this app renders tables server-side (Jinja), which keeps browser DOM work small.
- **Flask request memory / application context / gunicorn process:** each request allocates request context + `g`; Gunicorn's single worker process holds the Python heap across requests, so anything stored in module globals persists for the process lifetime. 2 threads share the process heap.
- **Worker memory:** one worker → one heap; worker recycling (Gunicorn `max_requests`) is not configured (**Proposed** if memory growth is observed).
- **Large datasets:** paginate (`sp_product_list(limit, offset)`), stream CSV exports (ExportService/streaming routes), avoid `fetchall()` of unbounded queries, use SQL aggregates instead of pulling rows into Python.
- **Generators:** produce items lazily (`contextmanager` in `get_cursor`), iterate DB extracts where possible.
- **Chunk processing:** the legacy data feed had chunk settings (`DATA_FEED_CHUNK_SIZE`), but that service was removed; ETL works in SQL set operations; job queue processes `BATCH_SIZE = 10` jobs per tick.
- **Profiling:** `tracemalloc` (Python), `psutil` (system memory — dependency already present), browser DevTools memory snapshots/heap profiler.

### Project scenarios
- **100,000 inventory records loaded into memory?** Do not load them: the list endpoint paginates (per_page bounded 5–100 in `ProductService.list_products`); reports aggregate in SQL; exports stream. Loading 100k rows into a Python list would cost tens of MB per request and block the single worker's GIL.
- **Render memory continuously increases?** Investigate with `psutil`/Render metrics: check cache sizes (`stats()` exposes `entries`, `max_entries`, `hits`, `misses`), unclosed connections (`_CHECKOUT_TIMES` leak check), background job queue rows accumulating, growing threads (only the worker and ETL thread should exist). Restarting the service is a short-term mitigation; the long-term fix is bounding the growth source.
- **Why not store large datasets in globals?** Module globals live for the whole Gunicorn process lifetime and are shared by both threads; they are the usual cause of "memory grows over time" and of cross-request data leaks (the TTL caches are bounded and invalidated, which is why they're safe).
- **Long dashboard sessions and memory:** each request builds a response and releases its context; the risk is client-side (browser heap) if charts are repeatedly recreated without `destroy()`, or if timers accumulate. Keeping charts server-data-driven with one instance per canvas avoids it.
- **Repeated chart instances:** Chart.js keeps `Chart.instances`; without `chart.destroy()` the old instance and its canvas listeners stay alive. Mitigate by destroying before re-creating.

---

## 27. Caching

### Concepts
- **Cache:** temporary storage of expensive results. **Hit** = found; **miss** = not found (compute + store). **Hit ratio** = hits / (hits + misses) — the cache exposes `hits`/`misses` in `stats()`.
- **TTL (time-to-live):** entries expire after N seconds. **Eviction:** LRU eviction when `max_entries` is exceeded (`OrderedDict.popitem(last=False)`, `move_to_end` on access).
- **Invalidation:** removing entries when data changes — here prefix-based `invalidate("prefix")` called from `cache_bust_*`.
- **Caching patterns:**
  - *Cache-Aside (lazy)* — app checks cache, on miss loads from DB and populates: **used** (`get_or_set(key, producer)`).
  - *Read-Through* — cache itself loads on miss (same idea, encapsulated).
  - *Write-Through* — write updates DB and cache together (not used; the app invalidates instead).
  - *Write-Behind* — write to cache, async persist to DB (not used).
  - *Write-Around* — writes go straight to DB, bypassing cache (effectively what happens: write to DB, then bust cache).
- **Redis / Memcached:** external in-memory key-value stores shared across processes. **Not installed.** **Flask-Caching:** not installed. The project has its own in-process cache module (`app/utils/cache.py`).
- **Browser caching / HTTP Cache-Control / ETag:** static assets referenced with `?v=<md5[:8]>` get `Cache-Control: public, max-age=31536000, immutable` (set in `_cache_versioned_static`); unversioned static requests still revalidate. A test (`test_asset_versions_match_content_hash`) fails if a `?v=` value doesn't match the file's md5 prefix — this is cache-busting discipline. ETag-based revalidation for HTML is not configured.
- **Cache stampede:** many concurrent requests miss the same key and all rebuild. Mitigated by the per-key lock in `get_or_set` (only one thread rebuilds, others wait and reuse).
- **Cache penetration:** repeated requests for nonexistent keys — not specially handled (each misses and returns quickly).
- **Cache avalanche:** mass expiry at once — TTLs are staggered per cache usage; acceptable for this scale.
- **Stale data:** prevented by busting caches on every mutation (`cache_bust_products/movements/purchase_orders/suppliers/settings/replenishment`); residual risk is a mutation path that forgets to bust.
- **Cache warming:** `get_or_set` warms on first request; there is no startup warm-up loop.

### Verified cache inventory (TTL, max entries)

| Cache | TTL | max | Used for |
|---|---|---|---|
| `products_cache` | 300 s | 128 | product lists/details, `ai_product_list` |
| `suppliers_cache` | 300 s | 64 | supplier list |
| `dashboard_cache` | 300 s | 32 | dashboard context (`dashboard:YYYY-MM-DD`) |
| `reports_cache` | 3600 s | 64 | heavy report queries |
| `global_cache` | 600 s | 20 | `reorder_count`, user settings, cross-request values |
| `api_cache` | 120 s | 100 | REST GET responses (`purchase_orders:board`, filters) |
| `landing_cache` | 600 s | 10 | public landing stats (named cache; route computes stats directly) |
| `monitoring_cache` | 60 s | 10 | monitoring DB stats |
| `eoq_cache` | 600 s | 16 | EOQ per-product table (`eoq:table`) |
| `replenishment_dashboard_cache` | 300 s | 16 | replenishment dashboard |
| `replenishment_alerts_cache` | 180 s | 32 | replenishment alerts |
| `users_cache` | 300 s | 1000 | user lookup for auth |

**Why connection pooling and caching are different:** pooling reuses **connections** (avoids TCP+TLS handshakes; bounds DB connections); caching avoids executing the **query** at all (stores results). A pooled connection still runs the query; a cache hit never touches the DB.

### Project scenarios
- **Dashboard KPI queries are slow:** `dashboard_cache` (300 s) holds the computed context; the first request after expiry runs SQL (measured `SLOW:` warnings when > 1 s), subsequent ones are instant. For reports, fact tables + `reports_cache` (1 h).
- **Cached stock values become outdated:** every movement calls `cache_bust_movements()` (products, dashboard, reports, global, movements API, eoq, replenishment) so the next read is fresh. If a write forgot to bust, stale data lasts at most the TTL (60–3600 s).
- **Multiple users accessing user-specific data:** per-user settings are keyed by user id in `global_cache` (`settings:{user_id}`); the dashboard itself is global (same data for all users, keyed by date), so sharing is correct.
- **Cache server becomes unavailable:** not applicable — the cache is in-process memory. If the process restarts, caches are empty (cold) and rebuild on demand (safe).
- **Inventory changes but cache invalidation fails:** with in-process invalidation there is no network failure; if the code path misses a bust, the TTL bounds staleness. In a future Redis architecture you would need retries + pub/sub invalidation (**Proposed**).
- **Application restarts:** all in-process caches, the `memory://` limiter store, and the job-queue thread state are lost; the DB is the source of truth, so the app recovers by cold-starting. The login lockout survives because it lives in `rate_limit_state`.
- **Repeated frequent queries:** covered by `get_or_set` (read-through with per-key lock).

---

# PART G — CONCURRENCY, LOAD, AND SYSTEM DESIGN

## 28. Request Handling and Parallel Processing

- **HTTP request handling:** Gunicorn (sync worker with 2 threads) accepts connections; each request is handled by a thread; WSGI → Flask.
- **Synchronous vs asynchronous:** Flask here is synchronous: a view blocks its thread until the DB returns. Async (asyncio) frameworks handle many I/O-wait requests per thread; the trade-off is ecosystem complexity.
- **Concurrency vs parallelism:** concurrency = tasks make progress by interleaving (threads on I/O); parallelism = tasks run at the same instant (multiple CPU cores/processes). Python threads give concurrency on I/O (psycopg2 releases the GIL while waiting); CPU work needs processes.
- **GIL:** one thread executes Python bytecode at a time in CPython; C extensions and I/O calls release it. Hence 2 Gunicorn threads help mainly during DB/network waits.
- **Gunicorn / WSGI / workers / threads:** master process + worker processes; each worker is a Python process running the Flask app; `--threads N` makes each worker sync-with-threads. Verified config: 1 worker, 2 threads, timeout 120 s.
- **Request queue:** the OS listen backlog + Gunicorn's worker accept loop queue waiting connections; no explicit application queue for HTTP requests.
- **Connection pools:** 20 psycopg2 connections per process; a request holds one only for the duration of its `get_cursor` block(s).
- **Database bottlenecks:** row locks (same product), statement timeout, single primary DB, heavy reports competing with writes.
- **Load balancing / horizontal scaling:** multiple instances behind a load balancer (**Proposed**); would require shared limiter/cache/session state.
- **Vertical scaling:** bigger instance (more CPU/RAM); with 1 worker, Python CPU is still single-process.
- **Stateless application design:** the Flask session cookie carries auth state; server-side state is in PostgreSQL (`user_sessions`) and in-process caches (not stateless across workers!). Caveat to mention honestly: the in-process caches and `memory://` limiter make the current deployment stateful per process.

**"How many users can the current application handle?"**
Never quote a number. Answer: *"No load test has been run. Structurally, the app runs 1 Gunicorn worker with 2 threads, a 20-connection DB pool, a 60 s statement timeout and a 120 s worker timeout. Capacity depends on query time; a typical dashboard request hits the cache for 300 s after the first call. To measure, run a load test (Locust/k6) against the deployed URL with increasing concurrency and record p95 latency and error rate."*

**"What happens when requests exceed capacity?"**
Threads busy → new connections wait in the accept queue → client-visible latency; Gunicorn timeout 120 s kills a stuck worker; pool exhaustion (`PoolError`) → alerts in `model_monitoring_alerts`; DB `statement_timeout` cancels slow queries; `lock_timeout` 5 s fails long lock waits; rate limiting returns 429 for abusive clients.

**"How would you handle 1,000 simultaneous requests?"**
Short term: keep responses cached (TTL), enable HTTP keep-alive/compression, add indexes, bound query times.
Long term (Proposed): multiple Gunicorn workers/instances behind a load balancer, Redis for limiter + cache + sessions, read replica for reports, queue for heavy work, async worker for exports, CDN for static assets.

**"How would you scale to enterprise usage?"**
Split read-heavy analytics (replica/OLAP), partition facts, incremental ETL, observability (metrics/tracing), autoscaling, CI/CD with migrations, HA database, SLOs.

---

## 29. Race Conditions and Data Consistency

### Concepts
- **Race condition:** result depends on timing of concurrent operations (e.g. two workers both read stock 1, both decide there is enough).
- **Lost update:** two transactions read the same value and both write, overwriting one change.
- **Dirty read:** reading uncommitted data (not possible at READ COMMITTED in PostgreSQL).
- **Non-repeatable read:** same row read twice gives different values (possible at READ COMMITTED between statements of one transaction).
- **Phantom read:** re-running a range query returns new rows (possible at READ COMMITTED; prevented at SERIALIZABLE/REPEATABLE READ caveats).
- **Transactions / isolation levels / row-level locking:** see §14.
- **Optimistic locking:** version column; update `WHERE id = %s AND version = %s`; if 0 rows updated, someone else changed it → retry. **Not implemented.**
- **Pessimistic locking:** lock before proceeding (`SELECT … FOR UPDATE`). **Implemented** inside `sp_movement_record` and `sp_po_transition`.
- **Atomic operations:** a single SQL statement/transaction that cannot be interrupted mid-way (procedure call with commit via `get_cursor`).
- **Idempotency:** the same request applied twice has the same effect as once. **Implemented** (`@idempotent`, `idempotency_keys`, unique index `(key, user_id)`; reserve-first `sp_idempotency_reserve`; replay of stored response/redirect).
- **Idempotency keys:** client-generated key sent with retries (header `Idempotency-Key` or hidden field); key scoped per user.
- **Duplicate submissions:** JS guard + idempotency + unique constraints.

### Inventory example: "two warehouse employees consume the last unit"
```
Initial stock = 1
Request A: sp_movement_record  OUT 1   → SELECT ... FOR UPDATE (locks row) → 1-1=0 → INSERT movement → UPDATE stock=0 → COMMIT
Request B: sp_movement_record  OUT 1   → waits for lock (lock_timeout 5s) → re-reads stock=0 → 0-1<0 → RAISE 'Insufficient stock: have 0, need 1' → ROLLBACK
```
Result: one success, one clean failure. This is the "safe solution" **and it is implemented** (in the procedure, not in Python).

### Scenarios where the design is not enough (be honest)
- **Supplier create concurrency:** two requests can both pass the case-insensitive name pre-check; the exact-match unique index blocks identical names but not case variants → **Proposed** `UNIQUE (LOWER(name)) WHERE deleted_at IS NULL`.
- **Optimistic locking:** not used; product metadata updates are last-write-wins (`sp_product_update`), stock is protected by procedures.
- **Multi-step UI actions without idempotency key:** a client that omits the key and double-submits could create two rows unless a unique constraint blocks it (PO number is unique → second create fails cleanly; products SKU unique; supplier name unique).
- **Job queue:** concurrency-safe claiming uses `FOR UPDATE SKIP LOCKED` in one transaction (`app/worker.py`), stale-running rows requeued after `STALE_MINUTES = 10` — a verified pattern worth citing as a race-handling example.

---

## 30. System Design Scenarios (20 answers)

For each: root cause → impact → investigate → short-term → long-term → concept → implemented or proposed.

**1. 1,000 simultaneous users.**
Cause: load above single worker capacity. Impact: queueing, slow pages, pool exhaustion. Investigate: Gunicorn queue, Render metrics, slow logs. Short: caching, rate limits, ensure indexes. Long (Proposed): multiple workers/instances + Redis (limiter/cache) + LB + read replica. Concepts: concurrency, pool, scaling. *Current support: single instance only.*

**2. 10,000 requests in a short period.**
Cause: burst or abuse. Impact: 429s for everyone on the shared IP bucket if behind a proxy without TRUST_PROXY; slow responses. Investigate: access logs, limiter responses (`429 RATE_LIMITED`). Short: per-IP limits (already 200/min default), tune `TRUST_PROXY`. Long: WAF/CDN, autoscaling. Concepts: rate limiting, backpressure. *Implemented: limiter; Proposed: autoscaling.*

**3. One million inventory records.**
Cause: data growth. Impact: slow lists/reports, index bloat, long ETL. Investigate: `EXPLAIN ANALYZE`, table/index sizes. Short: pagination (already), filters, indexes, fact aggregation. Long: partitioning, archival/soft-delete retention, cursor pagination, materialised views. Concepts: indexing, pagination. *Current: pagination + facts implemented; partitioning Proposed.*

**4. Slow dashboard queries.**
Cause: heavy scans/aggregations on products+movements. Impact: slow first load after cache expiry (>1 s warnings). Investigate: `EXPLAIN ANALYZE`, `SLOW` logs, cache hit/miss stats. Short: dashboard_cache (300 s), `reports_cache`, fact tables. Long: pre-aggregated daily summary table, web worker/materialised views. Concepts: caching, aggregation. *Implemented: cache + facts.*

**5. PostgreSQL unavailable.**
Cause: DB down/network. Impact: 500s; bootstrap fails fast in production. Investigate: connection errors (`OperationalError`), Render DB status. Short: retry once (stale connection only), fail fast messaging, connection keepalives. Long: managed HA/failover, read replica, status page. Concepts: availability, fault tolerance. *Implemented: retry-once, fail-fast; Proposed: HA.*

**6. Connection pool exhaustion.**
Cause: > 20 concurrent DB-bound requests or leaked connections. Impact: `PoolError`, 500s + alert. Investigate: `get_pool_stats()` (`in_use`), `_CHECKOUT_TIMES`, pool alert rows. Short: ensure every `get_cursor` exits (context manager), reduce query time. Long: PgBouncer/external pooler (Supabase pooler is supported via `DATABASE_URL`), smaller/faster requests. Concepts: pool, resource leak. *Implemented: pool + alert + teardown return.*

**7. Concurrent stock updates.**
Covered in §29 — row lock in `sp_movement_record`; second transaction fails cleanly. *Implemented.*

**8. Duplicate purchase orders.**
Cause: double submit/retry. Impact: double on_order and stock. Investigate: PO numbers, idempotency rows. Short: idempotency key + JS guard; unique `po_number`. Long: DB-level idempotency for every mutating API (already for decorated routes). *Implemented.*

**9. Database transaction failure.**
Cause: constraint violation/deadlock/timeout mid-transaction. Impact: rollback. Investigate: exception type (`UniqueViolation`, `RaiseException`, `DeadlockDetected`, `QueryCanceled`). Short: friendly mapping (`dberrors.py`), re-run request. Long: retries for deadlocks, smaller transactions. Concepts: ACID, deadlock. *Implemented: rollback + mapping.*

**10. Production deployment failure.**
Cause: bad build/start, missing env, DB unreachable. Impact: service down after deploy. Investigate: Render build/deploy logs, health check `/api/health`, startup logs (DB target line, fail-fast message). Short: fix env/rollback deploy. Long: CI checks, staged rollout. Concepts: deployment, health checks. *Implemented: health check + fail-fast; CI Proposed.*

**11. Application memory growth.**
Covered in §26. *Bounded caches implemented; worker recycling Proposed.*

**12. Server failure.**
Impact: downtime until restart. Short: Render restarts the service; sessions/caches are recreated (DB persists). Long (Proposed): multiple instances + LB, HA DB. Concepts: availability. *Not HA today.*

**13. Database backup and recovery.**
*Implemented:* `backup_service.py` (pg_dump wrapper, Fernet encryption, PBKDF2 key derivation, integrity hash, restore command with advisory lock, `system_backups` metadata, alert on failure) and admin backup routes. Recovery = restore the encrypted dump via the admin UI / service; tests cover encryption and advisory lock.

**14. Multiple warehouses.**
Implemented: `products.warehouse` (string), `dim_warehouse`/`dim_warehouse_scd`, warehouse filters and `/warehouses` analytics. One stock quantity per product row (a product belongs to one warehouse row) — a true multi-location-per-SKU model is **Proposed** (stock table per product+warehouse, movements carry warehouse).

**15. High availability.**
Not implemented; managed DB + health check only. Proposed: multi-instance, replicas, failover, backup/restore drills.

**16. Load balancing.**
Not implemented (single service). Proposed: multiple instances + LB; requires moving limiter/cache state to shared stores and disabling in-process assumptions.

**17. Monitoring production errors.**
Implemented: logging to stdout and `inventorylogix.log`; slow-request warnings >1 s; `/monitoring` page (DB stats, ETL state, login/activity stats); `model_monitoring_alerts` for ETL/backup/pool failures with dedup; optional routing via `alert_notifier.py` to email (SMTP), Slack webhook, or generic webhook (DB-only if unset). Proposed: Sentry/APM, uptime checks on `/api/health`.

**18. Adding a forecasting service.**
Proposed: new `ForecastService` reading `fact_movement_daily`; scheduled through the job queue (`job_queue` + `app/worker.py`); writes forecasts to a new table; reorder logic reads forecast; evaluate with MAE/RMSE/MAPE; expose via `/api/forecast/<sku>`; monitoring alerts on anomalies. Nothing ML exists today — do not claim it.

**19. Preserving historical inventory records.**
Implemented: soft deletes (`deleted_at`) on products/suppliers/movements/POs; audit triggers; SCD2 dimension tables preserve attribute history; `fact_inventory_daily` snapshots daily stock (last 30 days per `INVENTORY_HISTORY_DAYS`); backups. Proposed: longer retention/partitioning, immutable audit hash chain.

**20. Scaling without rewriting.**
Proposed path: keep blueprints/services/repositories; externalise cache/limiter/sessions (Redis); add workers/instances; move ETL/reports to replicas; keep stored procedures as the transactional core. The current layered structure allows this because routes/services don't depend on the cache implementation beyond `app/utils/cache.py`.

---

# PART H — DEPLOYMENT AND PRODUCTION

## 31. Gunicorn and Render

### Concepts
- **Development vs production server:** Flask's `app.run()` (Werkzeug dev server) is single-process, not hardened, auto-reloads — fine for development only. Production uses a WSGI server like Gunicorn.
- **WSGI:** the interface (`app(environ, start_response)`) between a server (Gunicorn) and a Python web application (Flask).
- **Gunicorn:** pre-fork WSGI server. Master process manages worker processes; each worker runs the app. Options: `--workers`, `--threads` (per worker, sync worker becomes threaded), `--timeout` (worker killed if a request exceeds it), `--access-logfile`/`--errorlog`.
- **Workers vs threads:** worker = OS process (isolated memory, own pool, own cache); thread = concurrency inside a worker sharing memory.
- **Worker timeout:** 120 s here (`--timeout 120`, also in `run.py`); a hung request can kill and restart the worker.
- **Render:** PaaS; deploys from GitHub; uses `render.yaml` blueprint (`buildCommand: pip install -r requirements.txt`, `startCommand: gunicorn run:app --workers 1 --threads 2 --timeout 120 --access-logfile -`, `healthCheckPath: /api/health`, region oregon, free plan). Environment variables set in the Render dashboard / blueprint (`FLASK_ENV=production`, `DATABASE_URL` wired from Render Postgres, generated `SECRET_KEY`, `RESEND_API_KEY` manual, `MAIL_FROM`, `MAIL_USE_TLS=true`, `PASSWORD_RESET_TTL_MINUTES=5`).
- **HTTPS:** terminated by Render at the edge; the app sets secure cookies and HSTS when `SESSION_COOKIE_SECURE` is true (default in production).
- **Deployment logs:** Render streams build logs and runtime logs (Gunicorn access + error logs go to stdout via `--access-logfile -`; `_log_slow` warnings appear in stdout).
- **HTTP status codes:** 200 OK, 201 Created, 302 redirect (form POST), 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 413 Too Large, 422 Unprocessable, 429 Too Many Requests, 500 Server Error.
- **Cold starts:** free tier sleeps the service when idle; the first request has to wake it (slow first response, not an error). Also bootstrap runs on start (fast path: `_schema_exists()` single query skips re-applying SQL).
- **Application crashes:** master restarts dead workers; a crash loop is visible in logs (startup exception, e.g. missing env → `_require_env("SECRET_KEY")` raises).
- **Database connectivity:** `DATABASE_URL` (Supabase pooler or Render Postgres connection string); pool of 20 per worker. On Render's free tier the DB may also sleep — first query reconnects; stale pooled connections are retried once.
- **Build and start commands:** see blueprint above. **Deployment rollback:** Revert the commit and deploy, or use Render's deploy history/rollback to a previous commit.
- **CI/CD:** Render `autoDeploy: true` deploys on push to the connected branch. There is no CI test gate configured (Proposed: run pytest before deploy).
- **Horizontal vs vertical scaling:** Render can increase instance size (vertical) or add instances (horizontal, requires shared state — see Part G).

### Production scenarios

**"Works locally, fails on Render."** Checklist (in order):
1. Environment: `FLASK_ENV=production`, `DATABASE_URL` present, `SECRET_KEY` set (startup fails fast if missing); `TRUSTED_HOSTS` includes the Render hostname — `render.yaml` relies on `RENDER_EXTERNAL_HOSTNAME` which Render injects automatically.
2. Build logs: dependency install errors (`requirements.txt`), Python version.
3. Start logs: `_log_database_target` line shows which host it resolved; `_ensure_database_configured` raises a readable error if the DB points to localhost.
4. Health check: `GET /api/health` returns DB connectivity.
5. Static assets: `tests/test_frontend_mitigations.py::test_asset_versions_match_content_hash` keeps `?v=` matching md5; if a template references a stale hash the browser may cache old CSS/JS.
6. Template caching: production mode caches Jinja templates; a template edit requires a restart/redeploy.

**"HTTP 500 in production."**
1. Find the traceback in Render logs (`LOGGER.exception("Server error: %s", err)`).
2. Identify the exception family: domain error (should have been caught), DB error (`UniqueViolation`, `ForeignKeyViolation`, `QueryCanceled` from statement_timeout), or code error.
3. Reproduce locally against a copy of the data; write a regression test.

**"Static CSS/JS files return errors."**
Check the `?v=` value equals the file's md5[:8] (the test enforces this), that the file exists under `app/static/...`, and that CSP allows it (`style-src 'self'`, `script-src 'self'`). `Flask-Compress` only gzips, it doesn't change paths.

**"Database connection fails."**
Check `DATABASE_URL` host/port/password, SSL mode, IP allow-list (Supabase pooler uses port 6543 in the deployed setup), Render DB status, and the pool alert rows in `model_monitoring_alerts`. `connect_timeout=15` bounds the wait; keepalives help idle connections.

**"A deployment breaks the application."**
Roll back the deploy to the previous commit (Render deploy history). Because schema changes are additive SQL files applied on boot (`init_schema` with `IF NOT EXISTS` patterns) the current code tolerates the older schema; a schema change that removes a column would break old versions — coordinate schema changes with deploys (**Proposed** migration discipline via Flask-Migrate/Alembic).

**"A schema change causes an older application version to fail."**
Root cause: code and schema versions are coupled. Short: roll back the schema change/restore backup. Long: backward-compatible migrations (expand → migrate → contract), migrations tracked in Alembic, deploy order: schema first, then code.

**Honest note on production metrics:** the project has no monitoring dashboards (APM) and no load-test numbers; describe the mechanisms present (logs, `/monitoring`, alerts, health check), not invented metrics.

---

# PART I — TESTING AND DEBUGGING

## 32. Software Testing

- **Testing:** systematic execution to find defects and gain confidence. **Verification** ("are we building the product right?") vs **validation** ("are we building the right product?").
- **Test case:** preconditions, input, expected result. **Test data:** inputs/fixtures (this project uses the dedicated `inventory_db_test` database).
- **Levels:** unit (function/class), integration (route+DB), system (whole app flows), acceptance (user requirements).
- **Types:** black-box (no internals; API/form tests), white-box (structure; unit tests of validators), smoke (critical GET pages), sanity (narrow check after a fix), regression (run suite after changes), performance/load/stress (not done — Proposed), security (tests for RBAC/CSRF/rate limits exist), database testing (procedures/triggers), API testing (JSON contracts).
- **Boundary-value analysis:** test at the edges — e.g. quantity 0, 1, huge; name length 1, 2, 150, 151; reorder point 0; `per_page` min 5 max 100.
- **Equivalence partitioning:** one representative per class (valid type, invalid type, negative quantity, nonexistent product).
- **Statement coverage / branch coverage:** percentage of statements/branches executed by tests. **No coverage report was generated** — do not quote a number.

## 33. Pytest and InventoryLogix Testing

- **Pytest:** Python test runner; discovers `test_*.py` / `test_*` functions (`pytest.ini` → `testpaths = tests`), executes, reports. Chosen for simple asserts (`assert x == y`), fixtures, parametrisation, plugins.
- **Test functions & assertions:** plain functions with `assert`; failure shows the expression values.
- **Fixtures:** `tests/conftest.py` creates the Flask `app` fixture (`create_app("testing")`), `client`, DB setup/cleanup; `auth_client` logs in without hitting the rate-limited login route (session injection), see `tests/test_frontend_mitigations.py::_session_client`.
- **Hermetic DB:** `TestingConfig` uses `inventory_db_test`; `conftest.py` refuses any DB name not ending in `_test` and clears `DATABASE_URL`/libpq host overrides so tests never touch production.
- **Parametrization:** `@pytest.mark.parametrize` for boundary cases (e.g. validators).
- **Mocking / monkeypatch:** `monkeypatch` to replace functions (e.g. ETL stage failures in `tests/test_issue03_regressions.py`), fake clocks (freezegun-compatible lockout code).
- **Flask test client:** `app.test_client()` sends requests without a network; used for routes/API/auth/CSRF tests.
- **Unit and integration tests:** validators/services/helpers (unit) vs route+PostgreSQL (integration).
- **Authentication testing:** `tests/test_auth.py`, `tests/test_auth_lockout.py`, `tests/test_auth_reset_token.py`, `tests/test_password_reset_flow.py`.
- **Authorization testing:** `tests/test_roles.py` (viewer read-only 403 on writes), admin self-protection, admin soft delete, admin session timeout.
- **Form validation testing:** `tests/test_form_endpoints.py` (suppliers/product/movement/admin forms; e.g. supplier create requires ≥1 product, duplicate supplier name rejected, invalid product creates nothing).
- **Error-path testing:** CSRF failures, 404/403/429/500 rendering, DB unique violations mapped to friendly errors.
- **Test coverage:** not measured in this guide.
- **Known state (verified):** 842 collected; 834 passed, 7 failed (pre-existing: 4 in `tests/test_issue04_rate_limits.py` expecting 10 attempts; 3 in `tests/test_job_queue_routes.py` ETL enqueue tests), 1 skipped.

### Project-specific test cases you should be able to describe (with the pattern)

| Case | Expected | Type |
|---|---|---|
| Login with valid creds | 302 to role home; session cookie; `user_sessions` row | Integration |
| Login wrong password ×5 | Lockout message; 429 per IP after 5/min | Integration |
| Protected route anonymous | 302 to `/auth/login` (HTML) or 401 JSON `/api/*` | Integration |
| Viewer POST `/products/new` | 403 | Authorization |
| Product create valid/invalid SKU, negative price, name too long | 302 + row / validation flash, no row | Boundary/API |
| Duplicate SKU | 409 (`DUPLICATE_SKU`) on API; friendly error on form; supplier create rolls back | Integration |
| Negative stock OUT | `MovementError("Stock-out would create a negative balance.")`; stock unchanged | Unit/Integration |
| Supplier create without products | Rejected, no supplier row | Form validation |
| Supplier duplicate name (case-insensitive) | Rejected "already exists" | Form validation |
| PO transition invalid (approved→received) | `POError` / `Invalid PO transition` from DB | Integration |
| PO receive partial | `received_quantity` accumulates; receipt + IN movement rows | Integration |
| Reorder candidate SQL matches Python deficit | `test_candidate_total_matches_rows` | Consistency |
| EOQ: D=1000, S=500, H=10 | ≈ 316.23 | Unit |
| EOQ guards (H=0, S=0, D=0) | `None` | Boundary |
| Dashboard renders KPIs | 200 + expected keys | Integration |
| DB failure on ETL stage | Original error surfaces; rollback; watermark unchanged (`test_issue03_regressions.py`) | Failure injection |
| Idempotent PO create double submit | Second returns replay (`Idempotency-Replayed: true`), 1 row | Integration |
| Cache bust on write | Stale value gone from `products_cache` after movement | Unit |

## 34. Debugging

- **Debugging:** locating the root cause of incorrect behaviour. **Error vs exception:** error = wrong result/defect (may not crash); exception = runtime signal raised when something abnormal happens.
- **Error types:** syntax (won't compile/import), runtime (crashes during execution: `ZeroDivisionError`, `KeyError`, DB errors), logical (runs but wrong result).
- **Traceback:** read from the **bottom** (exception type + message), then walk frames upward to your code (file:line).
- **Logging:** `logging` module; app config sets format and a `FileHandler` (`inventorylogix.log`); Render captures stdout; `LOGGER.exception` includes stack; `_safe_error` avoids leaking DSNs/secrets.
- **Breakpoints:** `breakpoint()`/`pdb` locally, VS Code/PyCharm debuggers; in tests use `pytest --pdb`.
- **Browser DevTools:** Elements (DOM/CSS), Console (JS errors, CSP violations), Network (requests, status codes, payloads, timing), Application (cookies/localStorage), Performance/Memory.
- **Network tab:** verify status, `Content-Type`, CSRF header, response JSON, `Idempotency-Replayed` header.
- **Console:** CSP violations (inline handler blocked), 404 static assets, JS exceptions.
- **DB query debugging:** run the SQL in psql with `EXPLAIN ANALYZE`; check parameters; inspect `statement_timeout`/`lock_timeout` errors (`QueryCanceled`); for lock waits query `pg_locks`/`pg_stat_activity`.
- **Flask debugging:** dev mode traceback + Werkzeug debugger (local only); production shows the 500 page and logs the traceback.
- **Production debugging:** Render logs, `/monitoring`, `/api/health`, `inventorylogix.log`, DB logs (if dashboard available), reproduce locally against a copy.
- **Root-cause analysis:** reproduce → isolate (which layer: route? service? SQL? browser?) → fix the cause not the symptom → add a regression test → verify (run the suite).

### Systematic troubleshooting procedures (8 scenarios)

1. **Route returns 404.** Check the URL rule in `url_map` (`flask routes` or read decorators); check method (POST vs GET); check `url_for` endpoint name; dynamic converters (e.g. `/products/<int:id>` with a non-number → 404); blueprint prefix (`/admin`, `/api`).
2. **Route returns 500.** See §10.4 debugging; look for the `Server error` log line; check if a DB error is uncaught (e.g. a new constraint); run the failing request in the test client.
3. **DB query returns no records.** Check filter values (whitespace, case), `deleted_at IS NULL` filters, joins on the right key (reports join `dp.sku = p.sku`), parameter order in `cur.execute`.
4. **Data saves but is not displayed.** The list is cached: check whether the mutation called the right `cache_bust_*`; check soft-delete filters; check the template loop variable name; check pagination/filters.
5. **Dashboard chart shows wrong values.** Verify the SQL aggregate against a manual query; check `data-*` JSON serialisation (`json_safe`); check null handling (`COALESCE`); check whether the cache holds an old value (TTL).
6. **JavaScript request fails.** Open Network tab: status 401 (session), 403 (CSRF/RBAC), 400 (CSRF token missing/invalid), 404 (wrong URL), 422/500 (server); inspect response JSON; check `X-CSRFToken` header and CSP console errors.
7. **Database transaction fails.** Read the exception: `UniqueViolation` → duplicate key (map in `dberrors.py`), `RaiseException` from procedure → read the `RAISE` message, `QueryCanceled` → statement_timeout, `DeadlockDetected` → retry ordering, `LockNotAvailable` → lock_timeout.
8. **Works locally, fails in production.** See Part H checklist (env, DB target, template cache, asset hashes, host allowlist, cold start).

---

# PART J — PRACTICAL CODING AND TECHNICAL DEMONSTRATION

## 35. Practical Python Exercises

### P1 — List and dictionary operations: group supplier product rows by index
**Problem:** The supplier form posts repeated `product_sku`, `product_name`, `product_warehouse`, `product_unit_price` fields in DOM order. Build one dict per product row, skipping rows with a blank SKU.
**Expected:** list of dicts aligned by index; blank SKU rows skipped without shifting the remaining rows.
```python
FIELDS = (("name", "product_name"), ("warehouse", "product_warehouse"),
          ("unit_price", "product_unit_price"))

def group_products(units, names, warehouses, prices):
    out = []
    for i, sku in enumerate(units):
        if not (sku or "").strip():
            continue
        out.append({
            "sku": sku.strip(),
            "name": names[i] if i < len(names) else "",
            "warehouse": warehouses[i] if i < len(warehouses) else "",
            "unit_price": prices[i] if i < len(prices) else "",
        })
    return out
```
**Explanation:** `enumerate` keeps the index across all parallel lists; each secondary list is indexed with a bounds check so a missing field cannot raise `IndexError`; blank SKUs are skipped but indices still line up because we iterate the SKU list, not a filtered list.
**Output:** `group_products(["A"," ","B"], ["a","x","b"], ["WH1","WH2","WH1"], ["1","2","3"])` → two rows (A and B).
**Common mistakes:** zipping filtered lists (misaligns rows); using `list.index` to find a row's position.
**Harder follow-up:** What if the browser omitted an input for row 2 entirely? (Answer: you cannot distinguish missing from empty with positional lists — the real form always submits all inputs of a rendered row.)

### P2 — Functions + exception handling: EOQ with validation
**Problem:** Implement `eoq(D, S, H)` returning a float, raising `ValueError` for invalid input (`D <= 0`, `S < 0`, `H <= 0`, non-numeric), and returning `None` for missing inputs (matching the project helper).
**Solution:** see `calculate_eoq` in §9.3; variant with raising:
```python
import math
def eoq_strict(D, S, H):
    try:
        D, S, H = float(D), float(S), float(H)
    except (TypeError, ValueError):
        raise ValueError("D, S and H must be numbers")
    if not math.isfinite(D) or not math.isfinite(S) or not math.isfinite(H):
        raise ValueError("inputs must be finite")
    if D <= 0 or S < 0 or H <= 0:
        raise ValueError("D > 0, S >= 0, H > 0 required")
    return math.sqrt((2 * D * S) / H)
```
**Common mistakes:** not catching `float("abc")` → `ValueError` from `float` is already a ValueError but the message is unhelpful; accepting `NaN`/`inf` (comparisons with NaN are always False, so `D <= 0` does not catch it → check `math.isfinite`). This exact bug was fixed in `app/security/validators.py::validate_positive_number`.
**Harder follow-up:** D=1000, S=500, H=10 → 316.2278; what happens if H is 0.0001? (Huge EOQ; the project caps numeric fields to DB limits and treats non-positive H as invalid.)

### P3 — Classes: a tiny repository/service pair
```python
class ProductService:
    def __init__(self, repo):
        self.repo = repo

    def create(self, payload):
        if not payload.get("sku") or len(payload["sku"]) < 2:
            raise ValueError("SKU must be at least 2 characters.")
        if self.repo.find_by_sku(payload["sku"]):
            raise ValueError("SKU already exists.")
        return self.repo.create(payload)
```
Explain: dependency injection of the repository makes the service unit-testable with a fake repo; the real code uses static methods + module-level `ProductRepository`.
**Common mistakes:** catching the exception and returning `None`; duplicating validation in both layers inconsistently.

### P4 — Decorators: timing / role check
```python
import time
from functools import wraps

def timed(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        t0 = time.time()
        try:
            return fn(*args, **kwargs)
        finally:
            dt = time.time() - t0
            if dt > 1.0:
                print(f"SLOW: {fn.__name__} {dt:.2f}s")
    return wrapper
```
Explain `@wraps` preserves `__name__`/`__doc__`; `finally` guarantees the log even on exceptions (like `_log_slow` after-request hook).
**Harder follow-up:** write a decorator that retries a function once on a specific exception (compare with `_RetryOnceCursor` retry-once semantics).

### P5 — File handling / generators: stream a CSV
```python
import csv

def export_rows(rows, out_path):
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sku", "name", "stock"])
        for r in rows:          # rows may be a generator: memory stays bounded
            w.writerow([r["sku"], r["name"], r["current_stock"]])
```
**Common mistakes:** forgetting `newline=""` (blank lines on Windows), building one giant string in memory instead of streaming.

### P6 — Inventory validation + transformation
```python
def apply_movement(stock, mtype, qty):
    if mtype not in {"IN", "OUT", "ADJUSTMENT", "RETURN"}:
        raise ValueError("Invalid movement type")
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    delta = -qty if mtype == "OUT" else qty
    new_stock = stock + delta
    if new_stock < 0:
        raise ValueError(f"Insufficient stock: have {stock}, need {qty}")
    return new_stock
```
This mirrors `sp_movement_record`'s delta logic exactly (ADJUSTMENT is additive in this implementation).

---

## 36. Practical Flask Exercises

### F1 — Minimal application factory + route
```python
from flask import Flask, render_template, request, redirect, url_for, flash

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "dev-only"  # real app: env SECRET_KEY via Config

    @app.route("/health")
    def health():
        return {"status": "ok"}

    @app.route("/products", methods=["GET", "POST"])
    def products():
        if request.method == "POST":
            name = (request.form.get("name") or "").strip()
            if len(name) < 2:
                flash("Name must be at least 2 characters.", "error")
                return redirect(url_for("products"))
            flash("Created", "success")
            return redirect(url_for("products"))
        return render_template("products.html")

    return app
```
Explain: `create_app` returns an app instance; `url_for` uses endpoints; POST→redirect→GET (PRG) prevents double-submit on refresh.
**Common mistakes:** `return render_template` on POST success (refresh resubmits), hard-coded paths in `redirect`.

### F2 — Reading repeated form fields
```python
skus = request.form.getlist("product_sku")   # returns a list in DOM order
names = request.form.getlist("product_name")
rows = [{"sku": s, "name": n} for s, n in zip(skus, names) if s.strip()]
```
`getlist` is the correct API for repeated names; `get` returns only the first value. (Why the project uses repeated plain names instead of `product_sku[]` with indexes: `request.form.getlist("product_sku")` only matches exact keys.)

### F3 — Login protection + role check
```python
from functools import wraps
from flask import abort
from flask_login import current_user

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not getattr(current_user, "is_authenticated", False):
            abort(401)
        if current_user.role != "admin":
            abort(403)
        return fn(*args, **kwargs)
    return wrapper

@app.route("/admin/backup", methods=["POST"])
@admin_required
def backup():
    return "ok"
```
In the project the stacking is `@login_required` then `@write_roles_required` / `@roles_required("admin")`.

### F4 — Error handlers
```python
@app.errorhandler(404)
def not_found(err):
    return render_template("errors/404.html"), 404

@app.errorhandler(500)
def server_error(err):
    app.logger.exception("Server error: %s", err)
    return render_template("errors/500.html"), 500
```

### F5 — Connecting to PostgreSQL inside a route (pattern used by the app)
```python
from contextlib import contextmanager

@contextmanager
def get_cursor(commit=False):
    conn = get_connection()
    cur = conn.cursor()
    try:
        yield cur
        if commit:
            conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        put_connection(conn)

@app.route("/api/products/<int:pid>")
def product(pid):
    with get_cursor() as cur:
        cur.execute("SELECT * FROM sp_product_find(%s)", (pid,))
        row = cur.fetchone()
    if not row:
        return {"success": False, "error": {"code": "NOT_FOUND", "message": "Product not found"}}, 404
    return {"success": True, "data": dict(row)}
```
Explain: parameterised SQL, guaranteed rollback, connection returned in `finally`.

---

## 37. Practical SQL and Psycopg2 Exercises

### S1 — CREATE TABLE with constraints
```sql
CREATE TABLE IF NOT EXISTS purchase_orders (
    id                SERIAL PRIMARY KEY,
    po_number         VARCHAR(50) UNIQUE NOT NULL,
    supplier_id       INTEGER NOT NULL REFERENCES suppliers(id),
    product_id        INTEGER REFERENCES products(id),
    quantity          INTEGER NOT NULL CHECK (quantity > 0),
    received_quantity INTEGER NOT NULL DEFAULT 0,
    unit_cost         NUMERIC(12,2) NOT NULL DEFAULT 0,
    status            VARCHAR(20) NOT NULL DEFAULT 'draft'
                      CHECK (status IN ('draft','approved','in_transit','received','cancelled')),
    eta_date          DATE,
    created_at        TIMESTAMP NOT NULL DEFAULT NOW(),
    deleted_at        TIMESTAMP
);
```

### S2 — INSERT/UPDATE/SELECT/DELETE (parameterised, via psycopg2)
```python
with get_cursor(commit=True) as cur:
    cur.execute(
        "INSERT INTO products (sku, name, warehouse, unit_price) VALUES (%s,%s,%s,%s) RETURNING id",
        (sku, name, warehouse, unit_price),
    )
    pid = cur.fetchone()["id"]

with get_cursor() as cur:
    cur.execute("SELECT sku, name, current_stock FROM products WHERE id = %s AND deleted_at IS NULL", (pid,))
    row = cur.fetchone()
```
Never do `"... WHERE sku = '%s'" % sku` — that is string formatting, not parameter binding.

### S3 — JOIN + GROUP BY + aggregate
```sql
SELECT p.warehouse, COUNT(*) AS skus, SUM(p.current_stock * p.unit_price) AS value
FROM products p
WHERE p.deleted_at IS NULL
GROUP BY p.warehouse
ORDER BY value DESC;
```

### S4 — Transaction with rollback
```python
try:
    with get_cursor(commit=True) as cur:
        cur.execute("SELECT sp_supplier_create(%s,%s)", (name, initials))
        sid = cur.fetchone()["sp_supplier_create"]
        cur.execute("SELECT sp_product_create(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (sku, pname, cat, wh, 0, rop, dr, oc, hc, price, sid))
except Exception as exc:
    # get_cursor already rolled back both statements
    flash(friendly_message(exc), "error")
```
**Common mistake:** opening a new `get_cursor` per insert (separate transactions) and trying to compensate manually — the project fixed exactly this by using one cursor.

### S5 — Stored procedure with row lock (structure of `sp_movement_record`)
```sql
CREATE OR REPLACE FUNCTION sp_record_out(p_product INT, p_qty INT, p_user INT)
RETURNS INT AS $$
DECLARE v_stock INT; v_id INT;
BEGIN
    SELECT current_stock INTO v_stock
      FROM products WHERE id = p_product AND deleted_at IS NULL
      FOR UPDATE;                                  -- row lock, serializes concurrent updates
    IF NOT FOUND THEN RAISE EXCEPTION 'Invalid product_id %', p_product; END IF;
    IF v_stock - p_qty < 0 THEN
        RAISE EXCEPTION 'Insufficient stock: have %, need %', v_stock, p_qty;
    END IF;
    INSERT INTO movements (product_id, type, quantity, user_id)
    VALUES (p_product, 'OUT', p_qty, p_user) RETURNING id INTO v_id;
    UPDATE products SET current_stock = v_stock - p_qty, updated_at = NOW()
    WHERE id = p_product;
    RETURN v_id;
END; $$ LANGUAGE plpgsql;
```

### S6 — Connection pool (concept)
```python
from psycopg2.pool import ThreadedConnectionPool
pool = ThreadedConnectionPool(1, 20, dsn=DATABASE_URL, options="-c statement_timeout=60000")
conn = pool.getconn()
try:
    ...
finally:
    pool.putconn(conn)   # MUST happen or the pool exhausts
```

### S7 — Error mapping (project pattern)
```python
import psycopg2.errors
def is_unique_violation(exc):
    return isinstance(exc, psycopg2.errors.UniqueViolation)
```

---

## 38. Practical JavaScript Exercises

### J1 — DOM manipulation + event delegation (product rows)
**Problem:** "+ Add product" clones a `<template>` row into `#product-rows`; a remove button inside a row removes it.
```js
const container = document.getElementById('product-rows');
const template = document.getElementById('product-row-template');
document.getElementById('add-product-row').addEventListener('click', () => {
  container.appendChild(template.content.cloneNode(true));
});
container.addEventListener('click', (e) => {
  if (e.target.closest('.remove-product-row')) {
    e.target.closest('.product-row').remove();
  }
});
```
**Explanation:** cloning `template.content` avoids HTML strings (no XSS risk); delegation listens once on the container and finds the row via `closest`.
**Common mistake:** attaching listeners inside the template clone without re-binding; using `innerHTML` instead of cloning.
**Harder:** keep at least one row — before removing, check `container.querySelectorAll('.product-row').length > 1`.

### J2 — Form validation before submit
```js
function validate(form) {
  const name = form.querySelector('input[name="name"]').value.trim();
  if (name.length < 2) { return "Name must be at least 2 characters."; }
  const price = Number(form.querySelector('input[name="unit_price"]').value);
  if (!Number.isFinite(price) || price <= 0) { return "Unit price must be greater than zero."; }
  return null;
}
```
The real app does this in `main.js` for `novalidate` forms and adds `aria-invalid` / `aria-describedby` error text.

### J3 — Fetch + JSON + error handling (supplier→product dropdown)
```js
async function loadProducts(supplierId) {
  const select = document.getElementById('po-product-select');
  select.disabled = true;
  select.innerHTML = '<option value="">Loading products...</option>';
  try {
    const resp = await fetch(`/api/products/by-supplier/${encodeURIComponent(supplierId)}`, {
      headers: { 'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content }
    });
    const data = await resp.json();
    if (!resp.ok || !data.success) throw new Error(data.error?.message || 'Failed to load products');
    select.innerHTML = '<option value="">— select product —</option>';
    for (const p of data.data || []) {
      const opt = document.createElement('option');
      opt.value = p.id;
      opt.textContent = `${p.sku} · ${p.name} (Rs ${Number(p.unit_price).toLocaleString()})`;
      select.appendChild(opt);
    }
    select.disabled = (data.data || []).length === 0;
  } catch (err) {
    select.innerHTML = '<option value="">Error loading products</option>';
    select.disabled = true;
  }
}
```
**Explanation:** `fetch` does not reject on HTTP errors → check `resp.ok` and the envelope's `success`; build options with `textContent` (no XSS); always reset disabled state in both branches.

### J4 — Promises and async/await
```js
// Parallel loading
const [products, suppliers] = await Promise.all([
  fetch('/api/products').then(r => r.json()),
  fetch('/api/suppliers').then(r => r.json())
]);
// Sequential dependency
const list = await fetch(`/api/products/by-supplier/${id}`).then(r => r.json());
```
**Harder:** what happens if two async calls resolve out of order (e.g. user switches supplier quickly)? Use a monotonically increasing `requestId` and ignore stale responses.

### J5 — Preventing duplicate submission
```js
const submitting = new WeakSet();
document.addEventListener('submit', (e) => {
  const form = e.target;
  if (submitting.has(form)) { e.preventDefault(); return; }
  submitting.add(form);
});
```
Client guard is UX; the server enforces idempotency with `Idempotency-Key`/hidden field.

### J6 — Chart.js create/update/destroy
```js
let chart;
function draw(canvas, labels, values) {
  if (chart) chart.destroy();           // prevents memory leak + duplicate canvas listeners
  chart = new Chart(canvas, {
    type: 'line',
    data: { labels, datasets: [{ label: 'Units out', data: values, borderColor: '#c9743a' }] },
    options: { responsive: true, maintainAspectRatio: false }
  });
}
```
**Explanation:** Chart.js diffs against stored data on `chart.update()`, which is cheaper than recreate; recreate only when the structure changes and always `destroy()` first.

---

# PART K — EXAMINER QUESTION BANK (DETAILED ANSWERS)

Levels: **L1** fundamental · **L2** intermediate · **L3** advanced/project implementation · **L4** difficult practical scenarios · **L5** external examiner's hardest questions. Every answer below is a 2–4 paragraph explanation you can speak, with the verified file, function or table named where it matters.

## 1. Project introduction

**L1 · What is InventoryLogix?**
InventoryLogix is a web-based inventory and logistics dashboard built with Flask and PostgreSQL. Its operational core records products (SKUs), suppliers, purchase orders, goods receipts and every stock movement; its decision layer turns that data into reorder alerts and EOQ-based order quantities; and its analytics layer renders dashboards, warehouse summaries and reports from a small star-schema warehouse that an ETL pipeline keeps up to date.

Internally, every request flows through a blueprint route into a service and a repository, then into one of 78 PostgreSQL stored procedures executed through a pooled psycopg2 connection (`app/database/connection.py`). The database — not Python — owns the hard invariants: `sp_movement_record` locks the product row and refuses to let stock go negative, `sp_po_transition` enforces the purchase-order state machine, and triggers write the audit trail. Stock values change only through movements, and the dashboard recomputes its KPIs from the operational tables and the fact tables.

**L1 · Who are its users?**
The permission model has three tiers stored in `users.role` with a database CHECK constraint: `viewer` (read-only: dashboards, inventory lists, reports), `manager` (all data writes: products, movements, suppliers, purchase orders, replenishment drafts), and `admin` (manager rights plus the `/admin/*` area: user management, backups, audit reports, notification center, log viewer, exports and activity analytics). Underneath that, `users.job_role` maps a user to one of ten hierarchy roles (from `inventory_director` down to `receiving_associate`) with a `ROLE_PERMISSIONS` map used by `permission_required(...)` in `app/security/roles.py`.

The important design point for the viva is that roles are enforced on the server, never by hiding buttons. Every mutating route is stacked `@login_required` then `@write_roles_required` (or `@roles_required("admin")`); a viewer who crafts a POST request receives 403. `reporting_manager_id` is an organisational visibility relationship only and never grants permissions.

**L2 · Which problem does it solve that a spreadsheet cannot?**
A spreadsheet cannot enforce a business invariant when two people write at the same time, cannot guarantee that a stock value and its movement history were written in the same atomic transaction, and cannot produce a tamper-evident audit trail. InventoryLogix solves those three problems inside PostgreSQL: `sp_movement_record` takes a `SELECT … FOR UPDATE` row lock on the product before computing the new stock and inserting the movement in the same transaction, and triggers (`trg_log_movement_create`, `trg_validate_movement`) record and validate every change.

The second problem is decision support. A spreadsheet shows numbers; InventoryLogix computes the reorder deficit, the EOQ-based suggested quantity (`max(EOQ, deficit)`), days of cover, ABC classes, stock turnover and slow movers, and estimates the annual saving of EOQ ordering against a monthly-ordering baseline (`ai_savings` in the dashboard route). That turns the dashboard from a passive report into a decision tool.

**L3 · Name the operational tables and one invariant each.**
The main operational tables are `products` (unique `sku`, non-negative `current_stock`, optional `supplier_id` FK, reorder point and cost inputs), `suppliers` (unique active name via `uq_suppliers_name_live`), `movements` (`product_id` FK with `ON DELETE RESTRICT`, type CHECK in IN/OUT/ADJUSTMENT/RETURN, positive quantity validated by the procedure), `purchase_orders` (unique `po_number`, status CHECK over draft/approved/in_transit/received/cancelled, supplier FK) and `goods_receipts` (linked to a purchase order). Users, sessions and audit live in `users`, `user_sessions`, `audit_log`, and idempotency in `idempotency_keys` with a unique `(key, user_id)` index.

Each invariant has an owner: the table constraint stops invalid rows even if application code is wrong; `sp_movement_record` enforces `stock + delta >= 0` under a row lock; `sp_po_transition` enforces the legal status graph and the `on_order` bookkeeping; soft deletion (`deleted_at`) preserves history because movements cannot be hard-deleted (`ON DELETE RESTRICT`). A good answer names both the constraint and the procedure because the examiner will ask “what if someone bypasses the UI?” — the database still refuses.

**L4 · A warehouse says “the system says 0 but we have 5 on the shelf” — what do you do in InventoryLogix?**
First you diagnose with the ledger, because you cannot edit `current_stock` directly: the product update procedure (`sp_product_update`) deliberately omits stock, and the edge comments cite the DB-021 rule that stock changes only through movements. Open `/movements` filtered by that product (or `/products/<id>` which lists recent movements), check the audit log for any unexpected rows, and compare the recorded IN/OUT with the physical count. Common causes are an OUT posted with the wrong quantity, a receipt not recorded yet, or a movement for the wrong product.

Second you correct the data with a movement, not with an UPDATE: record an ADJUSTMENT (additive in this implementation) or an IN with a reference such as “stock count variance” and a note explaining the physical count. The movement procedure locks the row, checks the balance cannot go negative, writes the movement and updates `current_stock` in one transaction, and the audit trigger records who did it. Then you verify the dashboard/reorder numbers refresh because `cache_bust_movements()` invalidated the affected caches. If you want a decrease, record an OUT with the same “stock count” reference, because ADJUSTMENT only adds in this version (an honest limitation).

**L5 · “You said it is an optimization dashboard — prove one optimization is real, not a chart.”**
Take the EOQ optimisation end to end. The formula `EOQ = sqrt(2DS/H)` is implemented in `app/utils/helpers.py::calculate_eoq(demand, ordering_cost, holding_cost)` with explicit guards: it returns `None` when inputs are missing, demand is non-positive, ordering cost is negative or holding cost is non-positive, so no division-by-zero and no nonsense quantity leaks out. `EOQService.per_product_table()` (`app/services/eoq_service.py`) computes it for every product that has demand and cost inputs and also returns the total annual cost `(D/Q)S + (Q/2)H`.

Then the optimisation becomes operational: `ReplenishmentService.calculate_replenishment_qty` computes `deficit = max(0, reorder_point - (current_stock + on_order))`, computes EOQ, and recommends `max(EOQ, deficit)` — never ordering less than the immediate deficit and never more often than EOQ implies. The dashboard’s `ai_savings` KPI compares, per product, the annual cost of ordering monthly (`D/12` per order) against the EOQ-optimal annual cost and sums the positive difference, so it is a measurable business number derived from the same formula, not a decorative chart.

---

## 2. Project motivation and objectives

**L1 · Three objectives of the project.**
First, data integrity: keep an accurate, auditable inventory record in PostgreSQL with integrity enforced at the database level — stored procedures with row locks for movements and purchase-order transitions, foreign keys, unique indexes, CHECK constraints and triggers for the audit log. Second, security: authentication and role-based authorization, CSRF protection, hashed passwords, rate limiting, a database-backed login lockout, CSP with per-request nonces and security headers.

Third, decision support and deployability: reorder alerts and EOQ-based replenishment suggestions, a dashboard and a star-schema warehouse for reports, a JSON API with an OpenAPI contract test, and a real deployment behind Gunicorn on Render with a health endpoint. All three objectives come from the same motivation: an inventory tool is only useful if people can trust its numbers and act on them, so the project optimises for correctness first, then trust, then insight.

**L2 · Functional vs non-functional requirement — one of each from the project.**
A functional requirement is a behaviour the system must do: for example “a manager can record a stock movement of type OUT and the system rejects it when it would make stock negative”, which is implemented by `POST /movements/new` → `MovementService.record` → `sp_movement_record` raising `Insufficient stock: have % need %`. Another is “the purchase-order form lists only products of the selected supplier”, implemented by `GET /api/products/by-supplier/<id>` plus a server-side check in `purchase_orders_create`.

A non-functional requirement is a quality the system must have: for example “login must be rate-limited and locked after repeated failures” — implemented with Flask-Limiter (`5 per minute` on `/auth/login`) and `AuthService` lockout (5 failed attempts in 15 minutes, Gate 1 in memory, Gate 2 in the `rate_limit_state` table). Another example is “slow requests must be visible in logs”, implemented by the `_log_slow` after-request hook that warns above one second. The distinction shows the examiner you understand that correctness and quality attributes are verified differently (tests for the first, rate-limit/lockout tests and logs for the second).

**L3 · Why was EOQ chosen instead of machine learning?**
EOQ was chosen because the decision it supports is a well-defined mathematical optimisation with three inputs already stored on each product — annual demand, ordering cost and holding cost — and its output is explainable to a warehouse manager in one formula. It is deterministic (the same inputs always give the same order quantity), needs no historical training data, and can be verified with a test (`sqrt(2DS/H)` for D=1000, S=500, H=10 is 316.23). That matters in an inventory context where the school and the examiner will ask “why 300 units?” and the answer must be a formula, not “the model said so”.

Machine-learning forecasting would be **Proposed**, not implemented. It needs a long, clean daily demand history per SKU, careful evaluation (MAE/RMSE/MAPE against a naive baseline) and a model lifecycle; the repository has none of that code today. The honest answer is that EOQ is the right first layer because it is the textbook baseline every forecasting layer would be compared against, and the star-schema `fact_movement_daily` table already gives a future forecasting service the time series it would need.

**L4 · Your project stores `lead_days` and `reliability`; how are they used in decisions?**
`lead_days` is defined on the supplier (`suppliers.lead_days`, validated 0–365) and stored through `sp_supplier_create/update`. The helper `calculate_reorder_point(avg_daily_demand, lead_days, safety_stock)` in `app/utils/helpers.py` exists and computes `avg_daily_demand * lead_days + safety_stock`, and the supplier card displays “Lead time: N days”. The honest limitation is that the current dashboard/replenishment flow does not automatically recompute a reorder point from the supplier’s lead time on every read; the reorder point is a stored field on the product and the suggested replenishment uses that field.

`reliability` is stored (default 90, validated 0–100) and displayed, but it is not derived from delivery performance — no on-time-delivery calculation exists. A strong answer says what you would do next: join goods receipts against PO `eta_date` to compute on-time percentage per supplier, and update reliability from that job (**Proposed**). That shows you know the difference between data that exists and logic that consumes it.

**L5 · If a manager asks “should we order now?”, what exactly does the app compute?**
The reorder candidate query in `ProductRepository.get_reorder_candidates` filters `deleted_at IS NULL AND reorder_point > 0 AND reorder_point > (COALESCE(current_stock,0) + COALESCE(on_order,0))` — in other words the product is flagged only if stock plus already-ordered quantity is below the reorder point. Note the crucial effect of `on_order`: an approved purchase order that is not received yet counts toward the coverage, so the alert stops firing while goods are on the way. The dashboard reorder count uses the equivalent `current_stock <= reorder_point AND on_order <= 0` form.

For a flagged product, `ReplenishmentService.calculate_replenishment_qty` computes `deficit = max(0, reorder_point - (current_stock + on_order))`, then `eoq = calculate_eoq(demand_rate, ordering_cost, holding_cost)` and `suggested_qty = max(eoq, deficit)` (adjusted for safety stock, rounded, minimum 1). Days of cover (`days_of_cover = stock * 365 / annual_demand`) gives the urgency in time. So “should we order now?” is answered by: is the deficit positive, what is the suggested quantity, and how many days of cover remain.

---

## 3. System architecture

**L1 · What is three-tier architecture?**
Three-tier architecture splits a system into presentation, application and data tiers. The presentation tier (HTML/Jinja2 templates, CSS, JavaScript, Chart.js/Plotly in `app/templates/` and `app/static/`) only displays data and accepts input; it does not talk to the database. The application tier (the Flask app: blueprints → services → repositories in `app/routes/`, `app/services/`, `app/repositories/`) contains routing, authentication, validation and business logic. The data tier (PostgreSQL: 36 tables, 78 stored procedures, triggers) stores data and enforces the invariants.

Each tier can change without breaking the others if the boundary is respected: you could replace Jinja pages with a JavaScript UI hitting the same `/api/*` endpoints, or move the database to a managed server by changing `DATABASE_URL`. In InventoryLogix the boundary is visible in the code: templates never execute SQL, and repositories never touch HTTP objects. The examiner may ask which tier owns validation — the answer is all three with different roles: the browser provides UX hints, the service tier validates business rules, and the database enforces constraints as the last line of defence.

**L2 · Monolith vs microservices: which is this and why?**
InventoryLogix is a single Flask monolith with one PostgreSQL database, deployed as one Gunicorn service (`render.yaml`: `gunicorn run:app --workers 1 --threads 2 --timeout 120`). It is layered internally — routes, services, repositories, stored procedures — but all modules ship in one process. That is a deliberate choice for a solo MCA project at this scale: the core operations are cross-table transactions (purchase order → goods receipt → stock movement → audit) which stay simple and ACID when they live in one database; one deploy target keeps operations manageable; and latency between modules is a function call, not a network hop.

Microservices would split suppliers, inventory, purchase orders and analytics into separately deployed services with their own data stores. Responsibilities become independent and each service can scale separately, but you then need service discovery, inter-service contracts, distributed transactions or sagas, centralised logging/tracing, and much more operational work — for a project with one developer and one database that cost is not justified. The honest architectural consequence is that the current design relies on single-process assumptions (in-process TTL cache in `app/utils/cache.py`, `memory://` limiter store); the natural growth path is multi-worker + Redis, not microservices.

**L3 · Trace a request from browser to DB and back, naming your files.**
Take `POST /purchase-orders` from a manager. The browser submits the form (with `csrf_token` and `idempotency_key` hidden inputs) to Flask. Werkzeug matches the URL rule registered in `app/routes/ui.py`; before_request hooks run (`_start_timer`, `_set_current_user_id` setting `g.user_id`, `_enforce_admin_session_timeout` for `/admin` paths only). Flask-Login loads `current_user` through `login_manager.user_loader` in `app/__init__.py` (which verifies the `session_token` against `user_sessions` via `UserRepository.find_by_id_with_session`); Flask-WTF validates CSRF; Flask-Limiter checks the rate budget; then the view decorators `@login_required`, `@write_roles_required`, `@idempotent()` run in order.

The view `purchase_orders_create` validates the supplier exists (`SupplierRepository.find`), the product exists and belongs to the supplier (`ProductRepository.find`), quantity/unit cost, and calls `PurchaseOrderRepository.create(payload)`. That opens `get_cursor(commit=True)` in `app/database/connection.py`, which borrows a pooled connection, sets `app.current_user_id` with `set_config(..., true)`, and executes `SELECT sp_po_create(%s,...)` in `app/database/procedures.sql`; the procedure inserts the row and returns its id; the context manager commits (or rolls back on exception) and returns the connection. The view calls `cache_bust_purchase_orders()`, flashes a success message and redirects (POST → Redirect → GET) to `/purchase-orders`; `after_request` hooks log slow requests and add security headers; the browser follows the redirect and renders `purchase_orders.html` from the board cache (`api_cache` key `purchase_orders:board`).

**L4 · Which layers would change if you moved cache to Redis?**
The cache lives in one module, `app/utils/cache.py`: `TTLCache`/`CacheProxy` classes and twelve named cache instances (`products_cache`, `dashboard_cache`, `api_cache`, ...), plus `get_or_set`, `invalidate(prefix)`, `make_key` and the `cache_bust_*` functions. Every caller already uses only that interface (`cache.get_or_set("key", producer)`, `cache_bust_products()`), so moving to Redis means replacing the implementation behind the same thin API — the callers in routes/services would barely change. That is the benefit of centralising cache logic in one file instead of scattering dicts through the codebase.

What would still need attention is semantics: Redis is a separate process, so `get_or_set`'s per-key `threading.Lock` (which prevents cache stampede within one process) must become a distributed lock (`SET NX` with TTL) or be accepted as a smaller race; key invalidation via `invalidate(prefix)` becomes `SCAN`/pattern deletion or an indexed key set (Redis `KEYS` should not be used in production); values must be serialised (JSON/msgpack) instead of storing Python objects by reference; and the cache becomes shared state that can fail independently, so callers need graceful degradation. None of this exists today — the current design explicitly documents "single-process by design: one gunicorn worker".

**L5 · What breaks first if you run 4 Gunicorn workers?**
The first failure is coherence of the in-process TTL cache: each worker has its own `CacheProxy` dictionaries, so a write handled by worker A calls `cache_bust_products()` only in A, while worker B keeps serving stale products/dashboard/report data until its TTL expires (60–3600 seconds). The second is the rate limiter: `RATELIMIT_STORAGE_URI = "memory://"` is per process, so a client gets 4× the allowed rate limit, and login throttling by IP becomes approximate. The login lockout is the exception — it is persisted in PostgreSQL `rate_limit_state` guarded by `pg_advisory_lock`, so the account-level lockout still holds across workers.

Some things keep working: the ETL advisory lock (`pg_try_advisory_lock(_ETL_LOCK_KEY)`) is database-level, so concurrent ETL runs across workers still skip; the idempotency table is database-level (unique `(key, user_id)`), so duplicate submits across workers are still caught; and the pool size becomes 4 × 20 = 80 connections, which may exceed the database limit. The fix order is: externalise the limiter store and cache (Redis), then add workers/instances, and size the pool per worker against the database connection limit.

---

## 4. System design

**L1 · Separation of concerns — example in your code.**
Separation of concerns means each part of the code has one job. In InventoryLogix the layers show it clearly: `app/security/validators.py` contains pure validation helpers (SKU pattern, positive numbers, string length), and `app/services/product_service.py::validate_payload` composes those into product business rules; `app/repositories/product_repo.py` only knows how to fetch and store products — it never validates; `app/routes/ui.py` only parses requests, calls services and chooses a response (render/flash/redirect); and `app/templates/` only formats data for display.

The database adds a second boundary: SQL lives in `app/database/procedures.sql` as `sp_*` functions instead of being scattered in Python. The benefits are testability (validators can be tested without Flask or a database), change isolation (a new constraint is edited in one SQL file), and clarity when something fails — a negative-stock error comes from the database layer, not from some hidden template logic.

**L2 · High cohesion and low coupling — where does the project do it well, and where not?**
High cohesion means one module holds closely related responsibilities; low coupling means modules depend on each other minimally and through clear interfaces. The project does well in the service layer: `EOQService` has only EOQ table and sensitivity logic (`app/services/eoq_service.py`); `MovementService` owns movement validation and record/list operations; `ReplenishmentService` owns deficit/EOQ/suggested quantity and draft PO creation. Each repository is thin and focused (`SupplierRepository`, `ProductRepository`, `PurchaseOrderRepository`). And the cache is a single module (`app/utils/cache.py`) that everything else calls through small functions.

The honest weaknesses: services call concrete repositories directly (ProductService calls `ProductRepository` instead of an injected interface), so unit-testing a service requires monkeypatching rather than substituting a fake — dependency inversion is only partially applied. And cached data lives as plain dicts shared by routes, which relies on callers not mutating them. Those are acceptable trade-offs for a small Flask app, and the improvement path (typing interfaces, dependency injection) is easy to describe.

**L3 · Explain the service and repository layer with one function each.**
Take recording a stock movement. `MovementService.record(product_id=..., mtype=..., quantity=..., ...)` (`app/services/movement_service.py`) is the business layer: it validates that a product is given, that the type is one of `ALLOWED_TYPES = {"IN", "OUT", "ADJUSTMENT", "RETURN"}`, that quantity is a positive integer, that the product exists, and it pre-computes the expected balance to raise a friendly `MovementError("Stock-out would create a negative balance.")`. Then it calls `MovementRepository.record(...)` (`app/repositories/movement_repo.py`), which is only responsible for calling the stored procedure `sp_movement_record` through `get_cursor(commit=True)` and returning the new id; database errors (`RaiseException` from the procedure, e.g. `Insufficient stock`) are translated via `db_error_message(exc)` into `MovementError`.

This split is what an examiner wants to see: business rules and friendly errors in the service; SQL execution in the repository; the heavy invariant in `sp_movement_record` with the `SELECT … FOR UPDATE` row lock. If the rule changes — say a new movement type — it is a change in the service (and the CHECK constraint/procedure), not in the route or the template.

**L4 · You must add “bulk import products from CSV” — what files, transaction strategy, idempotency, validation?**
The design would follow the existing layering. Add a route (e.g. `POST /products/import` under `ui_bp` or an API endpoint) that reads the uploaded file, a new `ProductImportService.import_csv(file, user_id)` in `app/services/`, and reuse `ProductRepository.create` / `sp_product_create`; add a reusable SQL function if bulk inserts are needed. Enforce a size limit (Flask already enforces `MAX_CONTENT_LENGTH = 5 MB`, returning 413) and a maximum row cap, mirroring the supplier form’s `MAX_SUPPLIER_PRODUCT_ROWS = 20` style of limiting work per request.

Transaction strategy: validate **all** rows first (SKU pattern via `validate_sku`, name length, warehouse, unit price positive/finite, duplicate SKU within the file and against `products`), then write the valid batch in **one** `get_cursor(commit=True)` transaction so a bad row rolls the whole import back — the same pattern `suppliers_create` already uses for supplier + products. For partial-import semantics you would instead commit per row and report a summary; choose one and be explicit. Idempotency: put `@idempotent()` on the route and use a client-generated key so retries replay the stored response; de-duplicate rows by SKU inside the file. Validation errors should respond with row numbers (flash lines or JSON `{row, field, message}`) and the user object/audit attribution flows automatically via `app.current_user_id`.

**L5 · Draw your deployment and mark single points of failure.**
The deployment is: user browser → HTTPS → Render web service (`inventory-logix`, region oregon) → Gunicorn (`run:app --workers 1 --threads 2 --timeout 120`) → Flask app → psycopg2 pool (20 connections) → PostgreSQL (Render Postgres in the blueprint or a Supabase pooler URL if `DATABASE_URL` is set that way). Render performs a health check against `/api/health`; logs go to stdout and `inventorylogix.log`; static assets are served by Flask with immutable `?v=` caching.

Single points of failure: the single Gunicorn worker process (one crash restarts the service, and its in-process cache/limiter vanish); the single instance (no load balancer, no second node); the single PostgreSQL database (no replica or failover); the Render platform itself. There are mitigations rather than fixes: `run.py` and `render.yaml` pin one worker so the cache is coherent; bootstrap is idempotent; backups are encrypted via `backup_service.py`; the health check detects DB connectivity failures. True high availability would require multiple instances behind a load balancer, a shared cache/limiter store and a failover-capable database — mark those as **Proposed**.

---

## 5. Python

**L1 · Mutable vs immutable with an example.**
A mutable object can change after creation (`list`, `dict`, `set`); an immutable object cannot (`int`, `str`, `tuple`, `frozenset`). In InventoryLogix, `ALLOWED_TYPES = {"IN","OUT","ADJUSTMENT","RETURN"}` in `MovementService` is a set used for membership checks, while `_SUPPLIER_PRODUCT_FIELDS` in `app/routes/ui.py` is a tuple of (key, field) pairs because it is a constant that should not be edited. `stock_status()` returns a tuple `("critical", "Critical")`.

Why it matters in practice: the TTL cache in `app/utils/cache.py` stores values by reference (its docstring says “only cache immutable snapshots”), and `_decorate(row)` in `product_repo.py` copies the psycopg2 `RealDictRow` with `dict(row)` before adding derived keys, so cached/returned rows cannot be mutated accidentally by another caller. Default mutable arguments (`def f(items=[])`) are the classic Python trap: the same list is shared across calls.

**L2 · What is a decorator and how does `functools.wraps` help?**
A decorator is a function that takes a function and returns a replacement function, letting you wrap behaviour around it without changing its body. Flask uses decorators heavily and so does InventoryLogix: `@login_required` checks the session, `@write_roles_required` (`app/security/roles.py`) aborts with 403 if `current_user.role` is not admin/manager, `@limiter.limit("5 per minute")` counts requests, `@idempotent()` reserves an idempotency key in `idempotency_keys` before running the view and can replay a stored response, and `@audit_action(...)` records an admin action in `audit_log`.

`functools.wraps(fn)` copies `__name__`, `__doc__`, `__wrapped__` from the original function onto the wrapper. Without it Flask would register every decorated view under the name `wrapper`, breaking endpoint names and `url_for`, and logs/tracebacks would be useless. The project’s decorators all use `@wraps(fn)`. Decorator order matters: `@login_required` must run before any decorator that reads `current_user.role`, otherwise an anonymous request would raise `AttributeError` instead of redirecting to login.

**L3 · Why is `get_cursor` a context manager and what does it guarantee?**
`get_cursor(commit=False)` in `app/database/connection.py` is a generator function decorated with `@contextmanager`. Entering the `with` block opens a pooled connection, wraps the cursor in `_RetryOnceCursor`, sets the `app.current_user_id` GUC with `set_config(..., true)` for audit attribution, and yields the cursor. On a normal exit, if `commit=True` the connection commits; on any exception the `except` block logs, calls `conn.rollback()` and re-raises; the `finally` block closes the cursor and returns the connection to the pool via `_record_connection_checkin`.

The guarantee is therefore threefold: no half-committed writes (rollback on error), the connection always goes back to the pool (no leaks that would exhaust the 20-connection pool), and the audit-attribution GUC is set for every statement in the transaction. Because a context manager is implemented as a generator, the code between `yield` and `finally` always runs, even on exceptions. Using plain `try/finally` would be equivalent but noisier; using a raw connection without rollback would risk leaving an aborted transaction on a pooled connection.

**L4 · Two threads call `products_cache.get_or_set("x", producer)` simultaneously — what happens?**
`TTLCache.get_or_set` implements a cache-aside read with a per-key rebuild lock to prevent a cache stampede (thundering herd). The first thread misses, takes a per-key `threading.Lock` from a `WeakValueDictionary` (so unused locks are garbage-collected), re-checks the cache inside the lock, then calls `producer()`, stores the result and releases the lock. The second thread misses, looks up the same per-key lock, waits, then re-checks inside the lock; it finds the value the first thread stored and returns it without calling `producer()` a second time. The cache’s own `self._lock` protects the `OrderedDict` structure and the hit/miss counters; the per-key lock serializes only the rebuild for that key.

The `WeakValueDictionary` detail is a neat point to mention: if the lock were stored strongly forever, every unique key would keep a lock object alive; the weak reference lets the key lock disappear when no thread holds it. Under the hood `get()` also does LRU maintenance (`move_to_end`) and expiry checks (`time.time() >= expiry`), and `set()` evicts the oldest entries beyond `max_entries` (from `OrderedDict.popitem(last=False)`).

**L5 · Why can `math.nan` pass `if number < 0` checks and how did you fix it?**
IEEE-754 NaN compares false against everything: `nan < 0` is `False`, `nan == 0` is `False`, `nan > 0` is `False`. So a validation function that only checks `if number < 0: raise ...` and `if not allow_zero and number == 0: raise ...` lets `float("nan")` through silently, and NaN stored into a `NUMERIC` column or used in comparisons would corrupt the checks/reporting; `float("inf")` similarly passes and would overflow `NUMERIC(12,2)` later at the database, producing an unhandled DB error instead of a validation message. This was fixed in `app/security/validators.py::validate_positive_number` by adding `if not math.isfinite(number): raise ValidationError(...)` after the conversion.

The same function now also catches `ValueError` from `float("abc")` (previously only `TypeError`/`InvalidOperation` were caught, so a non-numeric string escaped as an unhandled `ValueError`). The fix surfaced in the supplier/product service validation, and there is a test-level connection to the strict product validation (`ProductService.validate_payload` calls `validate_positive_number` for unit price and the EOQ trio).

## 6. Flask

**L1 · Flask vs Django — why Flask for this project?**
Flask is a microframework: it gives routing, request/response objects, Jinja2 templates and sessions, and everything else arrives as explicit extensions you choose (Flask-Login, Flask-WTF for CSRF, Flask-Limiter, Flask-Compress, Flask-Migrate). Django is batteries-included: ORM, admin site, forms, auth, migrations baked in. InventoryLogix chose Flask because its core logic lives in PostgreSQL stored procedures — row-locked movement recording, PO state transitions, triggers — and calling those through psycopg2 with explicit `SELECT sp_...(…)` statements is cleaner than fighting an ORM that wants to own the SQL.

The second reason is scope control: a solo MCA project benefits from a small, fully-understood codebase. The app needs exactly four extensions (auth, CSRF, limiter, compress) and a thin app factory in `app/__init__.py` that registers 14 blueprints, error handlers and hooks. Django would bring a large surface to learn/defend with little benefit. The trade-off is honest: I had to wire security myself — custom RBAC decorators, CSP headers, an idempotency decorator — whereas Django would have supplied some of that by default.

**L2 · Explain application factory and why tests benefit.**
`create_app(config_name)` in `app/__init__.py` is the application factory: instead of creating a global `app = Flask(...)`, it builds the Flask instance, loads the config class selected by `FLASK_ENV` (`DevelopmentConfig` / `ProductionConfig` / `TestingConfig` from `app/config/settings.py`), initialises extensions (`csrf`, `limiter`, `login_manager`), registers blueprints, context processors, error handlers and hooks, then bootstraps the database idempotently. `run.py` calls `create_app(_default_env())` for production/development, and `tests/conftest.py` calls `create_app("testing")`.

Tests benefit because each test session can obtain an isolated app configured for testing: `TestingConfig` sets `TESTING = True`, `WTF_CSRF_ENABLED = False`, `JOB_QUEUE_ENABLED = False`, and default `DB_NAME = inventory_db_test`; `conftest.py` additionally refuses any database whose name doesn’t end with `_test` and clears `DATABASE_URL`/libpq host overrides so the suite can never hit production. The factory also supports different configurations in the same process (e.g. migrating from test to production settings without module-level state). Without a factory, importing `app` would immediately run production bootstrap, making isolated tests and multiple configurations impossible.

**L3 · What happens between `@login_required` and `@write_roles_required` ordering?**
Decorators wrap a function from the inside out; the decorator closest to the function runs first when the call happens, and the outermost runs first at request time. In:

```python
@ui_bp.route("/products/new", methods=["POST"])
@login_required
@write_roles_required
@idempotent()
def product_create():
    ...
```

Flask calls the outermost wrapper (`login_required`), which checks whether the session has an authenticated user; if not, it redirects to `/auth/login?next=...` (or the `unauthorized_handler` returns 401 JSON for `/api/*`) and the request stops there. Only an authenticated request reaches `write_roles_required`, which checks `current_user.role in ("admin","manager")` and aborts 403 otherwise. Then `idempotent` runs its reserve/replay logic and finally the view.

Order is a real correctness issue: if `write_roles_required` ran before `login_required`, an anonymous user would crash with `AttributeError` on `current_user.role` instead of being redirected; if a role check were missing entirely, a viewer could call the POST directly. In `app/security/roles.py::roles_required` the wrapper reads `current_user.role` assuming the user is authenticated, and the docstrings state the decorator “must be stacked under `@login_required`”.

**L4 · A view throws inside `get_cursor(commit=True)` — trace the rollback and the flash.**
Suppose `suppliers_create` validates the supplier, validates the product rows, and then calls `SupplierService.create_with_products` → `SupplierRepository.create_with_products`, which opens `with get_cursor(commit=True) as cur:` and executes `sp_supplier_create` followed by `sp_product_create` for each product. If the third product insert raises (e.g. `UniqueViolation` on SKU), the exception propagates out of the `yield proxy` line: the generator resumes in the `except` block of `get_cursor`, which calls `LOG.LOGGER.exception(...)`, `proxy._conn.rollback()` and re-raises; the `finally` closes the cursor and records the connection check-in (returning it to the pool). Every statement in the transaction — the supplier insert and the first two products — is rolled back.

The service layer catches the exception in `SupplierService.create_with_products`: `is_unique_violation(exc)` is true → raises `SupplierError("That supplier or one of its product SKUs already exists.")`. The route catches `ValueError` (the base class of `ProductError`/`SupplierError`) and calls `flash(str(exc), "error")`, then returns `redirect(url_for("ui.suppliers"))`. The user sees the friendly message on the suppliers page and the database contains neither the supplier nor any product from the failed request. This exact behaviour is asserted by `tests/test_form_endpoints.py::test_supplier_create_invalid_product_creates_nothing`.

**L5 · Explain `ProxyFix`/`TRUST_PROXY` and the rate-limit key pitfall.**
Flask-Limiter needs a per-client key; `get_rate_limit_key()` in `app/extensions.py` returns `get_remote_address()`, i.e. the socket peer address `request.remote_addr`. Behind a reverse proxy (like Render), the socket peer is the proxy, so every client would share one IP and one rate-limit bucket — a handful of users would exhaust 200 requests/minute for everyone. The standard fix is Werkzeug’s `ProxyFix`, which rewrites `remote_addr` from `X-Forwarded-For`. But if you trust XFF unconditionally when the app is exposed directly, an attacker can send arbitrary `X-Forwarded-For` headers and rotate unlimited rate-limit buckets.

InventoryLogix makes trust explicit: `TRUST_PROXY` env flag (default **off**); in `create_app`, `if app.config.get("TRUST_PROXY"): app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)`. With `x_for=1`, Werkzeug uses the last entry in XFF — the hop added by the trusted proxy — not the client-controlled first entry, so a spoofed header cannot shift the bucket. The same logic protects the per-account lockout keyed in the database separately from IP. Default off means local/direct deployments are spoof-proof; deployments behind Render enable `TRUST_PROXY=on` (with the single trusted hop) so the limiter keys on the real client IP.

---

## 7. Jinja2

**L1 · `{{ }}` vs `{% %}`.**
`{{ ... }}` is a print expression: the value is evaluated and inserted into the output, escaped for HTML when autoescape is on (`.html` templates). `{% ... %}` is a statement that controls template structure but produces no output by itself: `{% if %}`, `{% for %}`, `{% block %}`, `{% extends %}`, `{% set %}`, `{% include %}`. Filters (`|tojson`, `|default`, `|length`) are applied inside expressions: `{{ stats.series|tojson }}`.

In `landing.html`, `<title>InventoryLogix | Inventory Command Center</title>` is static; `{{ '{:,}'.format(stats.movements) }}` prints a formatted number; `{% for d in stats.dates %}<text …>{{ d }}</text>{% endfor %}` loops; and `{% extends "base.html" %}` on app pages captures the page body inside `{% block content %}`. Understanding the difference is what lets you debug rendering errors: “UndefinedError” or a missing block is a statement/structure problem, while an empty cell is usually an expression/undefined-value problem.

**L2 · How does template inheritance work in your app?**
`app/templates/base.html` is the layout: it defines `<html data-theme>`, head assets (CSS with `?v=` hashes, Chart.js/Plotly/GSAP vendor scripts), topbar navigation (role-gated), flash stack, `<main id="appMain" class="fade-in">{% block content %}{% endblock %}</main>`, footer and shared scripts (`main.js`, `http-client.js`, `session-handler.js`). Each page starts with `{% extends "base.html" %}` and overrides `{% block title %}` and `{% block content %}`; smaller partials are included with `{% include "_replenishment_po_modal.html" %}` and pagination markup comes from `_macros/pagination.html`.

This gives one place to change chrome: adding a CSP nonce, a nav link, or a script tag in `base.html` applies everywhere. It also keeps pages focused on their own content, which makes the role-based conditionals readable — the navigation hides admin links with `{% if current_user.role == 'admin' %}`. One debugging lesson from the project: Flask caches compiled templates in production mode, so an edit to `base.html` needs a server restart (this actually caused stale-template confusion during development).

**L3 · How does the CSRF token get into every form?**
Flask-WTF’s `CSRFProtect` (initialised in `app/extensions.py`, `csrf.init_app(app)` in `create_app`) makes a `csrf_token()` helper available in Jinja2. Every POST form includes `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />` — for example in `suppliers.html`, `purchase_orders.html`, `product_form.html`, `movement_form.html` and the login/register templates — and AJAX calls such as the PO product fetch set the header `X-CSRFToken` from the `<meta name="csrf-token">` value in `base.html`.

On each POST/PUT/PATCH/DELETE request, the extension checks the submitted token against the token bound to the session; on mismatch or absence it raises a CSRF error (HTTP 400). Tokens are time-limited (`WTF_CSRF_TIME_LIMIT = 8 hours`). The GET requests are exempt (they must not mutate state — the app uses the POST→redirect→GET pattern). In tests, `TestingConfig` disables CSRF (`WTF_CSRF_ENABLED = False`) so the test client can POST without tokens; production keeps it enabled.

**L4 · Is `|safe` used on any user input? Why does it matter?**
No — none of the templates applies `|safe` to user-supplied data; the guide’s earlier audit confirmed this and the filters are absent from `suppliers.html`, `purchase_orders.html`, `reports.html` and the rest. Jinja2 autoescapes `{{ }}` in `.html` templates, so a product name like `<script>alert(1)</script>` renders as text, not executable HTML. `|safe` would tell Jinja “this string is already safe HTML — do not escape”, which turns any stored user data into a stored-XSS vector.

Defence in depth: besides autoescaping, the app sets a Content-Security-Policy with a per-request nonce so only scripts carrying the nonce execute (`script-src 'self' 'nonce-…'`), and JavaScript builds dynamic DOM with `textContent` (e.g. the PO product `<option>`s) rather than `innerHTML`. If you ever need to render a rich snippet (e.g. an email body), sanitise it server-side or construct DOM via `textContent` — do not use `|safe`.

**L5 · Could SSTI happen through a flash message?**
No. Server-side template injection requires user input to be treated as template source code (e.g. `render_template_string(user_input)` or `Template(user_input).render()`). In InventoryLogix, user input reaches templates only as variable values: `flash(f"Supplier added with {len(product_payloads)} product(s)", "success")` stores a plain string in the session; `base.html` prints it with `{{ message }}`, which is HTML-escaped and never re-parsed as Jinja syntax. So a message containing `{{7*7}}` renders literally as `{{7*7}}`, not `49`.

If the app ever used `render_template_string` on a user-controlled string, SSTI would be possible; grep shows it isn’t used that way. The audit’s conclusion: the only template compilation happens through `render_template("file.html", ...)` with fixed template names.

---

## 8. HTML5

**L1 · Three semantic tags and their role.**
`<header>` wraps the site navigation/heading area (in `landing.html` the fixed nav; in app pages the topbar); `<main>` wraps the primary page content and is the landmark screen readers jump to (`<main id="appMain" class="fade-in">` in `base.html`); `<section>` groups thematically related content (`<section class="hero">`, `<section id="features">`, `<section id="preview">` on the landing page). Semantic tags describe meaning rather than appearance, which helps accessibility tools, keyboard navigation and SEO, and they give the CSS layering hooks (`main, header, footer { position: relative; z-index: 2 }`).

Other semantic elements used: `<article>` for supplier cards/POs, `<nav>` for the nav links, `<footer>` for the page footer, `<form>` with `label` + input associations, and `<table>` with `<thead>/<tbody>` for inventory, movements and reports. Attributes carry behaviour: `role="dialog" aria-modal="true" aria-labelledby="..."` on modals, `aria-expanded` on toggles, `aria-live="polite"` on the flash stack/toast region.

**L2 · Why `novalidate` on forms?**
`novalidate` tells the browser to skip its native constraint validation so the app can show its own consistent error UI and rely on server-side validation as the authority. Forms like `suppliers.html` and `purchase_orders.html` use it; `main.js` then validates the fields in JavaScript, adds `aria-invalid="true"` and an error message linked with `aria-describedby`, and clears the error on input (`clearFieldError`). The server still re-validates everything in the service layer, because client validation can be bypassed with curl or DevTools.

The benefit is consistent styling and accessible error announcements instead of browser bubble tooltips that vary by browser; the risk is that if `main.js` fails to load, the user gets no immediate hint until the server responds — which is acceptable because the server rejects invalid data and flashes a message. Tests pin the contract: `tests/test_frontend_mitigations.py::test_main_js_validates_novalidate_forms` asserts that `novalidate` forms remain covered by `main.js`.

**L3 · Why do forms have hidden `csrf_token` and `idempotency_key`?**
`csrf_token` is Flask-WTF’s synchronizer token: it proves the POST came from a page served by this site with the same session, preventing cross-site request forgery. The server-side `CSRFProtect` extension rejects unsafe requests without a matching token (400). Every form template includes it: `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />`.

`idempotency_key` connects a form submission to the `@idempotent()` decorator (`app/utils/idempotency.py`): the decorator reads the header `Idempotency-Key`/`X-Idempotency-Key` for API calls, falling back to the hidden form field for HTML forms (`_get_idempotency_key`). When a key is present, the decorator reserves it in `idempotency_keys` (unique `(key, user_id)`), executes the view once, stores the response (JSON for API or the redirect Location for forms), and on a retry with the same key replays the stored response/redirect marked `Idempotency-Replayed: true` rather than executing the write twice. `main.js` guards the UI against double clicks and fills/sets the key.

**L4 · A modal’s submit button lives outside the `<form>` — how does it submit?**
HTML5’s `form` attribute on a button associates it with a form by id even though the button is outside the `<form>` element. In `suppliers.html` the form has `id="supplier-form"` inside the modal body, while the footer (pinned below the scrollable body, so it is always visible) contains `<button class="btn btn-primary" type="submit" form="supplier-form">Add supplier</button>`. Clicking it submits the form exactly as if the button were inside it — all inputs and the hidden `csrf_token`/`idempotency_key` are included.

This structure solved a real UX bug: the earlier modal was taller than the viewport and its submit button required scrolling. The footer sits outside the scrolling `.modal-body` (the modal is a flex column with `overflow: hidden`; `.modal-body` scrolls; `.modal-footer` stays). A related detail: the button must be `type="submit"`; a `<button>` with no type inside a form would default to submit, but in the footer there is no form ancestor, so `form="…"` plus `type="submit"` is required. Also `data-modal-close` was added to text “Cancel” buttons because the existing `.modal-close` class carries the 30px icon-button styling.

**L5 · What accessibility attributes does your page rely on and why?**
The flash stack and toast region use `role="alert"`/`aria-live="polite"` so screen readers announce status messages without moving focus. Modals use `role="dialog" aria-modal="true" aria-labelledby="…title"`, and `main.js` traps Tab focus inside the open modal and restores focus to the trigger on close; close buttons have `aria-label="Close modal"`. Toggles use `aria-expanded` (theme button, burger menu, filter dropdown buttons with `aria-controls`). Form validation adds `aria-invalid="true"` plus `aria-describedby` pointing to the error text (created/updated by `main.js`).

Decorative elements are hidden from assistive tech (`aria-hidden="true"` on the Three.js canvas, dim overlay, noise layer, shot bar dots, scroll sentinel). The page also supports keyboard users with `:focus-visible` outlines, `scroll-padding-top` to keep anchors clear of the fixed nav, semantic landmarks, and `prefers-reduced-motion` overrides so motion-sensitive users get a static page.

---

## 9. CSS3

**L1 · Specificity order.**
When two rules set the same property on an element, the winner is decided by: origin/!important, then specificity, then source order. Specificity is a triple (a, b, c): inline styles (a), id selectors (b), classes/attributes/pseudo-classes (c), element/pseudo-elements (0,0,1 for an element like `h1`). Example from the project: `#supplier-form-modal .form-grid { grid-template-columns: repeat(3, minmax(0,1fr)); }` (one id + one class) beats the generic `.supplier-add-form .form-grid { grid-template-columns: repeat(2, …); }`; `html[data-theme="light"] .kpi` (attribute + class + element) overrides `.kpi` for the light theme.

Specificity explains several project decisions: new modal overrides were scoped under `#supplier-form-modal` rather than editing shared `.form-grid` rules; theme overrides use `html[data-theme="light"] …` consistently; and long chains are avoided because the interface stops being predictable when every rule fights with `!important`. Use DevTools’ computed styles to see which rule won and from which file/line.

**L2 · Difference between `position: fixed` and `sticky`; how does a transformed ancestor affect fixed?**
`position: fixed` pins the element to the viewport (it does not scroll with the page) **provided** no ancestor creates a containing block for fixed elements. `position: sticky` behaves as relative until the scroll reaches a threshold (`top: 76px`), then sticks within its scroll container — the `.topbar` is sticky (`position: sticky; top: 0; z-index: 10`).

A containing block for fixed elements is created by any ancestor with `transform` (other than `none`), `perspective`, `filter`, `backdrop-filter`, `contain: paint/layout`, or `will-change: transform`. That is exactly the bug fixed on the landing page: `.fade-in` used `animation: fade-in 400ms ease both`; with `fill-mode: both` the final keyframe (`transform: translateY(0)`) kept a transform on `<main>`, so every `position: fixed` modal inside `<main>` was anchored to the document rather than the viewport and required page scrolling. Changing `both` → `backwards` returns `<main>` to `transform: none` after the animation, and modals became viewport-anchored. A second related fix: `landing.css` gives `main` a `z-index: 2` while `.topbar` has `z-index: 10`, so modal backdrops (inside main) paint under the topbar; the modal layer now starts below it with `padding-top: 91px`.

**L3 · Why do `.filter-bar` and `.report-filter-row` need `z-index: 30`?**
Both filter rows contain dropdown menus that are absolutely positioned inside them, and the bars themselves use `backdrop-filter` (a frosted-glass effect) to sit over the table. `backdrop-filter` creates a **stacking context** for the element — it becomes the root for z-index comparison of its descendants. The tables below use `position: relative`/sticky elements that also participate in stacking. Without a z-index on the filter bar, its own stacking context sits at `auto` and the later table (with `position: relative`) paints **above** the absolutely positioned dropdown menus, so clicking “Warehouse” opens a menu that is hidden behind the table rows.

Setting `position: relative; z-index: 30` on `.filter-bar` and `.report-filter-row` lifts the whole stacking context above the table (the table's sticky header uses z-index 2, report cards 1). There is a regression test (`tests/test_frontend_mitigations.py::test_filter_bar_zindex_regression_guard`) that fails if either selector loses `position: relative` or `z-index: 30`, because the bug came back before. The same pattern (position + z-index) is documented in the project conventions for any dropdown inside a glass container.

**L4 · Dark/light theme: how is it implemented and persisted?**
The theme is a `data-theme` attribute on `<html>` (`"dark"` default, `"light"` optional) combined with CSS custom properties: `:root` defines the dark palette (`--bg: #04070f`, `--panel` etc.) and `html[data-theme="light"]` overrides the same variables (`--bg: #f0f4fa`, `--ink: #0f172a`, accent `#0369a1`). Every component uses the variables (`var(--surface)`, `var(--text-secondary)`, `var(--border)`, `var(--accent)`), so switching the attribute re-themes the whole app without JS touching each element. The landing page and app pages both start with an inline script in `<head>` that reads `localStorage` (`stockflow-theme` / `theme`) and sets `data-theme` before first paint to avoid a flash.

Persistence and switching: the theme toggle button in the topbar (`#themeToggle` on landing, `auth-theme-toggle` on auth pages) flips the attribute between dark and light and writes both localStorage keys. The `auth-bg.js` Three.js module watches `data-theme` with a `MutationObserver` and updates its wave/particle colours, and `body.classList.toggle('ink-dark')` coordinates the landing’s adaptive ink. CSS also declares `color-scheme: dark light` for native form controls/scrollbars. Transitions are applied on `background-color`, `border-color`, `color`, `box-shadow` through the theme-transition variables (disabled during switching by `html.theme-switching`).

**L5 · Explain how `prefers-reduced-motion` disables your hero animations.**
Two layers cooperate. CSS: animations/transitions for the new landing hero are defined so they only apply when motion is acceptable — e.g. the scroll-driven hero exit is wrapped in `@supports (animation-timeline: scroll()) { @media (prefers-reduced-motion: no-preference) { … } }`, and the global reduced-motion media query at the end of `landing.css` sets `animation-duration: .01ms !important; transition-duration: .2s !important`, forces `.reveal` and `[data-anim]` to `opacity: 1; transform: none; filter: none`, and resets the hero title lines (`html.js .hero-title .line > span { transform: none }`), the shot frame (`html.js .shot-frame { opacity: 1; transform: none }`) and hides the sheen (`display: none`).

JavaScript: the inline landing script checks `matchMedia('(prefers-reduced-motion: reduce)').matches`; if true it adds the `hero-ready` class immediately (so no entrance runs), the count-up cards write their final numbers directly instead of animating, and the pointer-tilt listener on the screenshot is not attached. The Three.js module (`auth-bg.js`) also reads `RM = matchMedia(...).matches` and renders a single static frame instead of the `requestAnimationFrame` loop. So a motion-sensitive user gets the same content in a static layout, and the design remains compliant with accessibility expectations.

---

## 10. JavaScript

**L1 · `var` vs `let` vs `const`.**
`var` is function-scoped and hoisted (declared anywhere in the function but initialised `undefined` until its line), and it attaches to the global object when declared at top level — it causes classic loop-closure bugs. `let` is block-scoped (visible only inside the `{ }` block where declared), is hoisted but in a Temporal Dead Zone until initialisation, and does not create a global property. `const` is also block-scoped but the binding cannot be reassigned; the value itself can still be mutated if it is an object or array (e.g. `const arr = []; arr.push(1)` is valid, `arr = []` is a TypeError).

The project’s scripts use `const` by default and `let` when reassignment is needed: e.g. in the landing script `const $ = s => document.querySelector(s)` and `const reduceMotion = matchMedia(...).matches`, while the count-up helper uses `let` for the `t0`/`D` values; the PO modal uses `const supplierSelect = …` and mutates its properties (`productSelect.disabled = true`). Using `var` in new code would be flagged in review.

**L2 · Promise states and `async/await` equivalence.**
A Promise has three states: **pending** (operation not finished), **fulfilled** (resolved with a value) and **rejected** (failed with a reason); once settled it cannot change. `.then(onFulfilled, onRejected)` / `.catch` / `.finally` register reactions; the returned Promise resolves with the callback's return value or rejects with its thrown error. `async function f() { … }` is syntactic sugar: calling it returns a Promise; `await p` suspends the async function until `p` settles (resolving value or throwing the rejection) without blocking the thread. The rest of the event loop keeps running while it waits, and the continuation runs as a microtask.

Example from the project: the PO modal handler is `supplierSelect.addEventListener('change', async function() { const resp = await fetch(...); const data = await resp.json(); ... })`. This is equivalent to `fetch(...).then(r => r.json()).then(data => …)`, but `try/catch` around `await` behaves like `.catch`. Important: `await` only pauses the async function; a synchronous event handler (e.g. a click handler) still runs to completion. If a rejection is uncaught, it becomes an unhandled promise rejection (visible in console) — the project always wraps `await fetch` in `try/catch` and shows an error state (`Error loading products`).

**L3 · `fetch` and HTTP errors — why `resp.ok` matters; CSRF header name.**
`fetch()` resolves its Promise as soon as the HTTP response headers/status arrive; it **does not reject** on HTTP 4xx/5xx. Only a network failure (DNS, offline, CORS) rejects. So code must check `resp.ok` (status 200–299) or inspect the JSON envelope (`data.success`) — the project checks both in the PO modal: `if (!data.success) throw new Error(data.error || 'Failed to load products')`, and treats `!resp.ok` as failure too (the API returns `{success:false, error:{code,message}}`).

CSRF: for non-GET requests that use `fetch`, Flask-WTF reads the header `X-CSRFToken` (`request.headers.get('X-CSRFToken')`), so the JS sends `headers: { 'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content }`. For normal `<form>` submissions the hidden `csrf_token` input carries the same token. Other headers: `Content-Type: application/json` for JSON bodies. HTTP status handling in the app: 200 OK, 201 created, 400 CSRF/bad request, 401 unauthenticated (JSON for `/api`), 403 forbidden, 404 not found, 409 duplicate in progress, 413 too large, 422 validation error, 429 rate limited, 500 server error.

**L4 · Why a console error in a CSP-protected page?**
The Content-Security-Policy in `app/security/headers.py` sets `script-src 'self' 'nonce-<random>'`. Inline event-handler attributes (`onclick="..."`, `onsubmit="..."`) are inline script and do **not** carry a nonce — browsers block them and print “Executing inline event handler violates the following Content Security Policy directive 'script-src …'” in the console. That is why legacy markup using `onsubmit="return confirm(...)"` produced console errors on some admin/inventory pages; the fix pattern used in the project is declarative: `data-confirm` on forms is handled by `main.js` (`form[data-confirm]` submit listener calls `confirm(msg)`), and the draft-PO modal’s close buttons use the `.modal-close` class or `data-modal-close` handled by the shared modal controller.

The lesson in viva terms: a CSP that allows inline handlers would let any injected script run, so the right fix is never to add `'unsafe-inline'` to `script-src`; it is to move behaviour into external scripts (loaded from `'self'` or with a nonce) and use data attributes. The exact same pattern applies to inline `<script>` blocks — the project’s inline scripts all carry `nonce="{{ csp_nonce }}"`, and static JS files are served from `'self'`.

**L5 · Two async requests resolve out of order — how do you guard the UI?**
This is the “last response wins” race: suppose changing the supplier fires `fetch('/api/products/by-supplier/1')`, and before it resolves the user picks supplier 2, firing `…/2`. If request 1 resolves after request 2, the older list overwrites the newer one. The same class of bug appears in search-as-you-type. There are two standard guards: (a) sequence token — keep a module-level `let currentRequest = 0`; each fetch captures `const mine = ++currentRequest` and after `await` checks `if (mine !== currentRequest) return;` before touching the DOM; (b) AbortController — keep the previous controller and call `controller.abort()` before starting a new request, so the stale fetch throws `AbortError` and is ignored.

In the current `purchase_orders.html` code the handler is a single `change` listener on the supplier select that rebuilds the list; the UI risk is limited because each handler awaits its own fetch and the user cannot realistically trigger a second supplier change while the first is pending? — actually the handler does not disable the select, so a fast second change can race; adding the sequence guard is a **Proposed** hardening. If the examiner asks for proof: the localStorage/test coverage does not include a race test; you would write one with delayed mocked fetch responses resolving out of order and assert the DOM shows the second supplier’s list.

## 11. PostgreSQL

**L1 · Primary key vs foreign key.**
A primary key uniquely identifies a row in its table and is implicitly NOT NULL + UNIQUE (e.g. `products.id SERIAL PRIMARY KEY`). A foreign key is a column (or set) in one table that references a primary/unique key in another table, enforcing referential integrity: `movements.product_id REFERENCES products(id) ON DELETE RESTRICT` means you cannot insert a movement for a non-existent product and cannot hard-delete a product that has movements; `products.supplier_id REFERENCES suppliers(id) ON DELETE SET NULL` means a product may have no supplier and, if a supplier row were hard-deleted, the product's supplier would be cleared.

The operational difference matters: primary keys identify; foreign keys connect and protect. In InventoryLogix the FKs also document the model — movements belong to a product and optionally a user; purchase orders belong to a supplier and optionally a product; goods receipts belong to a PO. Because movements use `ON DELETE RESTRICT`, the application uses soft delete (`deleted_at`) everywhere instead of hard deletes, preserving history that POs and audit logs reference.

**L2 · Explain ACID with your transactions.**
ACID is Atomicity, Consistency, Isolation, Durability. **Atomicity**: a transaction is all-or-nothing. Example: supplier creation runs `sp_supplier_create` then `sp_product_create` for every product row inside one `with get_cursor(commit=True)` block (`SupplierRepository.create_with_products`); if the second product fails, the `except` in `get_cursor` calls `conn.rollback()` and the supplier from the same transaction is undone — verified by `test_supplier_create_invalid_product_creates_nothing`. **Consistency**: constraints and triggers hold after the transaction — `sp_movement_record` refuses a negative stock, `sp_po_transition` refuses an illegal status jump, unique indexes block duplicate SKU/PO numbers.

**Isolation** (PostgreSQL default READ COMMITTED): concurrent transactions do not see each other's uncommitted changes, and a `SELECT … FOR UPDATE` in `sp_movement_record` waits for a competing transaction's lock before re-reading the row. **Durability**: after COMMIT, the change survives a crash (PostgreSQL WAL; Render Postgres manages the storage). A practical illustration of atomicity in PO receiving: `POService.receive` wraps the status change, the `goods_receipts` insert and the stock movement into one transaction so you can never have a receipt without its stock effect, or a stock IN without the receipt row.

**L3 · Write the SQL for reorder candidates.**
The candidate predicate used in `ProductRepository.get_reorder_candidates` is:

```sql
SELECT p.id, p.sku, p.name, p.current_stock, p.reorder_point, p.on_order, ...
FROM products p
WHERE p.deleted_at IS NULL
  AND p.reorder_point > 0
  AND p.reorder_point > (COALESCE(p.current_stock, 0) + COALESCE(p.on_order, 0))
ORDER BY (p.reorder_point - COALESCE(p.current_stock, 0) - COALESCE(p.on_order, 0)) DESC
LIMIT %s OFFSET %s;
```

The logic: `reorder_point > 0` skips products that do not track a reorder level; `reorder_point > current_stock + on_order` fires only when the deficit is positive **and** nothing is already on order — an approved or in-transit PO adds to `on_order` in `sp_po_transition`, so the alert stops until the goods arrive. The dashboard uses the equivalent form `current_stock <= reorder_point AND on_order <= 0`. `COALESCE` guards NULLs (stock/on_order are NOT NULL in schema, but defensive SQL is harmless). Ordering by the deficit shows the most urgent SKUs first; the repository returns `(rows, total)` and the servicing layer computes deficit/EOQ/suggested quantity per row.

**L4 · Two sessions try to sell the last unit — how does PostgreSQL prevent oversell here?**
`sp_movement_record(p_product_id, 'OUT', 1, …)` starts with `SELECT current_stock INTO v_stock FROM products WHERE id = p_product_id AND deleted_at IS NULL FOR UPDATE`. The `FOR UPDATE` clause acquires a row-level exclusive lock: session A proceeds, session B blocks (up to `lock_timeout = 5 s`) until A commits or rolls back. A computes `v_delta = -1`, checks `v_stock + v_delta < 0` → `1 - 1 = 0` is fine, inserts the movement, updates `products.current_stock = 0`, commits and releases the lock.

Session B now acquires the lock, re-reads the row (READ COMMITTED returns the latest committed version, `current_stock = 0`), computes `0 + (-1) < 0`, and executes `RAISE EXCEPTION 'Insufficient stock: have %, need %'`. The procedure aborts and `get_cursor` rolls back — no movement row, stock still 0. One success, one clean domain error; never `-1`. That is pessimistic locking inside the procedure; no Python read-then-write is involved. If a future path updated stock with a conditional `UPDATE products SET current_stock = current_stock - %s WHERE id = %s AND current_stock >= %s` and checked `rowcount`, that would be an optimistic/atomic alternative — not what is implemented.

**L5 · Read committed vs serializable; where would you need the higher level in this app?**
Under READ COMMITTED (the PostgreSQL default), each statement sees the latest committed snapshot at its start. Two anomalies remain possible: a transaction that reads the same row twice can see different values (non-repeatable read) and a re-run range query can see new rows (phantom read) because the snapshot refreshes per statement. REPEATABLE READ fixes those by taking one snapshot for the whole transaction (PostgreSQL's implementation is snapshot isolation; write conflicts abort one transaction). SERIALIZABLE additionally detects and aborts transactions whose interleaving would be impossible in a serial order — the strongest but most abort-prone level.

In InventoryLogix the critical concurrency (stock) is handled by the explicit `FOR UPDATE` row lock inside the procedure, and PO transitions lock the PO row — those don't depend on a higher isolation level. You would need SERIALIZABLE if you moved the stock rule out of the procedure into Python read-then-write logic, or if a business rule depended on a range query being stable (e.g. "count all pending POs then decide") without locks. The honest answer: the current design uses READ COMMITTED plus targeted row/advisory locks, which is the right tool; higher isolation levels would add retry complexity with no gain here.

---

## 12. Psycopg2

**L1 · What is a cursor? What does `commit()` do?**
A cursor is the handle through which SQL is sent on a connection and results are read (`cur.execute(...)`, `cur.fetchone()/fetchall()`). PostgreSQL actually executes statements inside a transaction; the cursor queues the statement on the connection and holds the result set. In InventoryLogix every connection uses `RealDictCursor`, so rows are dicts (`row["current_stock"]`) instead of positional tuples — much more readable and robust to column order.

`conn.commit()` makes all changes made since the last commit/rollback permanent and ends the transaction (post-commit a new transaction starts on the next statement). `conn.rollback()` discards them. psycopg2 opens transactions implicitly on the first execute — there is no autocommit by default — which is why `get_cursor(commit=True)` explicitly commits on success and `get_cursor` rolls back on exception. If you forget commit, the changes are never visible to other sessions and vanish when the connection closes or is reset.

**L2 · Why parameterised queries prevent SQL injection.**
In `cur.execute("SELECT * FROM sp_product_find(%s)", (product_id,))`, the SQL text and the value are sent to PostgreSQL **separately** as parameters; the server parses the query text first (the `%s` placeholder is part of the plan) and then binds the value as data. So a value like `"1; DROP TABLE products;--"` is treated as the string argument to the function, not as SQL syntax. String interpolation (`f"… WHERE sku = '{sku}'"` or `%` formatting) glues user input into the query text, so the database parses the injected fragment as code — that is the injection.

The codebase follows this everywhere: `sp_*` calls, `cur.execute("… WHERE id = %s", (po_id,))`, `LIKE %s` with parameters. Where SQL structure must vary (sort column, sort order), the code never concatenates raw input — `MovementService.list_movements` validates `sort_by in {"created_at","type","product","user","quantity"}` and `sort_order in ("asc","desc")` before use, falling back to defaults. The OpenAPI/contract tests and code review enforce the pattern; there is no place that builds SQL from request data.

**L3 · Why is the connection returned in teardown and what happens if not?**
`get_connection()` in `app/database/connection.py` takes a connection from the `ThreadedConnectionPool` (`pool.getconn()`), stores it in `g.db` along with `g.db_pool`, and returns it. Flask runs `close_connection` on `teardown_appcontext` (registered with `app.teardown_appcontext(close_connection)`): it pops `g.db`/`g.db_pool` and calls `pool.putconn(db)`, returning the connection to the pool so the next request reuses it. `get_cursor` also records check-in/checkout timestamps (`_record_connection_checkout/_record_connection_checkin` in `_CHECKOUT_TIMES`) for leak detection and `get_pool_stats()` reports `in_use`.

If a connection is never returned, it stays checked out: after 20 leaked requests the pool is exhausted and `pool.getconn()` raises `psycopg2.pool.PoolError`. `get_connection()` catches `PoolError`, fires `_alert_pool_exhausted()` (a deduplicated alert row in `model_monitoring_alerts`) and re-raises, so the 21st request fails with a 500. That is why every DB access goes through the `with get_cursor(...)` context manager — its `finally` closes the cursor and records the check-in — and why direct `get_connection()` use is avoided. The pool size is `DB_POOL_SIZE` (default 20, same for min and max to avoid churn).

**L4 · Pool exhausted — what does the app do and how do you confirm?**
When all 20 connections are checked out, the next `pool.getconn()` raises `psycopg2.pool.PoolError`. `get_connection` catches it, calls `_alert_pool_exhausted()`, which builds a `generate_pool_exhaustion_alert(active=len(_CHECKOUT_TIMES), pool_size=_POOL_SIZE)` alert and persists it via the monitoring service into `model_monitoring_alerts` (deduplicated), and then re-raises; the exception is unhandled by the route → 500, logged by the 500 handler (`LOGGER.exception`). So the user sees an error page, but the operator sees an alert row and slow-request/error logs.

How to confirm from the page: the Monitoring page (`/monitoring`, cached for 60 s via `monitoring_cache`) reports DB stats and pool stats; `get_pool_stats()` returns `{pool_0: {pool_size: 20, max_connections: 20, in_use: N}}` for each pool; `get_pool_utilization()` exists as a snapshot; and the alert rows are visible through the monitoring service/system alerts table. During diagnosis you would check `in_use` near 20, look for requests holding connections too long (a query in a loop and a slow statement, since `statement_timeout` is 60 s), and confirm connection teardown runs on every path. Remediation: keep `get_cursor` usage scoped to one operation, avoid nested `get_cursor` calls that hold two connections on the same request, and consider PgBouncer/external pooler (like the Supabase pooler on 6543) if concurrency grows.

**L5 · Stale connection after DB restart — what is `_RetryOnceCursor` doing and why once only?**
Pooled connections can die while idle (database restart, network drop, server-side idle timeout). The next request gets a connection that looks open but whose socket is dead; the first `execute` raises `psycopg2.InterfaceError` or `OperationalError`. `_RetryOnceCursor` wraps the connection/cursor and intercepts `execute`-family calls; on the **first** execution of a cursor (`self._executed` starts False), if the error is `InterfaceError`/`OperationalError` and not a `QueryCanceled` (statement timeout), it rolls back the dirty transaction, closes the cursor, returns the bad connection to the pool with `close=True` (evicting it), gets a fresh connection (`pool.getconn()` or `get_connection()`), sets `g.db` to it, and retries the same statement **once**. If the retry fails, the error propagates.

Why once: the retry exists for the stale-connection case (the statement never reached a healthy server, so re-executing is safe); retrying repeatedly could loop on a genuinely broken database and mask the failure. It only retries the FIRST execute of a cursor — after a statement has executed, the transaction may already contain uncommitted work whose re-execution would be unsafe, and post-first failures should surface to the caller. And `QueryCanceled` is excluded because that is a statement_timeout (the query was too slow, not the connection stale) — retrying would just time out again. This is verified by tests in `tests/test_database.py` / issue-regression tests.

---

## 13. Authentication

**L1 · Authentication vs authorization.**
Authentication answers “who are you?” — proving identity by verifying credentials (username + password) or a session token. Authorization answers “what are you allowed to do?” — checking the authenticated identity's roles/permissions against the requested action. InventoryLogix separates them cleanly: `AuthService.authenticate()` authenticates and creates a session; Flask-Login keeps the identity on `current_user`; then decorators (`@login_required` for authentication) and `@write_roles_required`/`@roles_required`/`@permission_required` (for authorization) decide access.

A failure in each gives a different HTTP status: unauthenticated → 302 redirect to login for HTML or 401 JSON for `/api/*` (custom `unauthorized_handler`); authenticated but wrong role → 403. A common viva trap is to think hiding a button is authorization — it is not; the server-side check is the authorization, the hidden button is only UX.

**L2 · How does Flask-Login store login state?**
Flask-Login stores the user id in the Flask session cookie: key `_user_id`, plus `_fresh` (whether the session is fresh after login). The Flask session is a signed (itsdangerous) cookie — readable by the client but not forgeable without `SECRET_KEY`. `login_user(user)` writes these keys; `logout_user()` removes them and clears the session. On each request `login_manager.user_loader` receives the stored id string and must return the user object (or `None`).

InventoryLogix adds a server-side layer beyond the cookie: on login, `AuthService.authenticate` calls `sp_auth_finish` which creates a row in `user_sessions` and returns a `session_token`, stored in `session["session_token"]`. The custom `_load_user` in `app/__init__.py` wraps the lookup: when a `session_token` exists it calls `UserRepository.find_by_id_with_session(uid, token)` (one round trip) and if the session is not active (`session_active` false) it removes `_user_id`, `_fresh`, `session_token` from the session and returns `None`. So a logout (`sp_session_end`), a password reset or an admin revoke invalidates the cookie on the server. Login sets `login_user(user)` **without** `remember=True` — only a browser-session cookie, no persistent remember cookie; closing the browser ends the login.

**L3 · What happens when a password is reset while a user is logged in elsewhere?**
The password reset flow consumes the single-use token, updates `password_hash`, and deactivates existing sessions for that user (the `user_sessions` rows become inactive / `session_token` no longer valid). On the other device’s next request, Flask-Login calls `user_loader`, which calls `UserRepository.find_by_id_with_session(uid, token)`; the returned row has `session_active` false, so `_load_user` pops `_user_id`, `_fresh` and `session_token` from the session and returns `None` — the request is treated as anonymous and `@login_required` redirects to login (or 401 for `/api/*`). This is verified by `tests/test_password_reset_flow.py::test_reset_password_revokes_live_session` and the related reset tests.

The same mechanism covers admin revoke and explicit logout (`logout_user()` plus session ended). The session-token design is a deliberate hardening over plain Flask-Login cookies: a stolen cookie can be invalidated from the server without waiting for the cookie to expire. It also explains why password reset invalidates everyone: the requirement is that a reset proves the account may have been compromised, so old sessions must die.

**L4 · Explain the two-gate login lockout and why both exist.**
`AuthService` limits failed logins in two layers while holding `_failed_logins_lock` for the whole check → verify → record sequence (preventing a TOCTOU race where N concurrent wrong-password attempts could exceed the limit). **Gate 1 (in memory)** keeps `_failed_logins[uid] = [timestamps]`; entries older than `LOCKOUT_MINUTES` (15) are discarded; if 5 entries remain the user is locked with the remaining minutes. It is fast (no DB round trip) and works with the test fake-clock strategy (freezegun) and per-process. **Gate 2 (PostgreSQL)** uses `rate_limit_state` via `sp_check_rate_limit(username)`, `sp_record_failed_attempt(username)` and `sp_clear_rate_limit(username)`, guarded by `pg_advisory_lock` so the count is shared across processes.

Why both: Gate 1 serialises concurrent attempts inside one worker and gives precise timestamps; Gate 2 persists the counter across workers/restarts — the comment in the code notes Flask-Limiter’s `memory://` store is per process while this per-account lockout “stays on PostgreSQL”. Without Gate 2, restarting the service or adding a worker would reset the lockout; without Gate 1, the per-account check would be a race and a slower path (a DB query for every login attempt). On success both layers are cleared (`sp_clear_rate_limit` and `_failed_logins.pop(uid)`), and failed attempts are audited (`user.login_failed` in `audit_log`). Independently, Flask-Limiter limits `/auth/login` to 5 requests per minute per IP.

**L5 · Why does the app set `login_user(user)` without `remember=True`?**
Because the requirement is a browser-session login only: the session ends when the browser closes. `login_user(user)` without `remember` sets the Flask-Login session keys (`_user_id`, `_fresh`) in the session cookie with no expiration (a session cookie), so the browser discards it at close. `remember=True` would set a separate persistent remember cookie with a long expiry; its token would still authenticate the user after the browser reopens, which in an inventory app on shared warehouse machines is a real risk (an unattended terminal stays logged in).

The choice was also a product decision: the “Remember me” checkbox was removed from the login form, and the route sets `login_user(user)` explicitly with the code comment “No remember cookie: only the browser-session cookie is set”. Combined with the server-side `session_token` check and the 30-minute sliding admin session timeout for `/admin/*` (`_enforce_admin_session_timeout`), the login lifetime is bounded. Trade-off to mention if asked: users re-login more often; the alternative would be a short-lived remember cookie (`REMEMBER_COOKIE_DURATION`) for convenience at the cost of persistence.

## 14. RBAC

**L1 · Name the three roles and their powers.**
`users.role` has three values constrained by `users_role_chk`: `viewer`, `manager`, `admin`. A **viewer** can read: dashboards, inventory lists, movements, suppliers, purchase orders, reports, EOQ calculator — read-only pages. A **manager** can additionally write: products, movements, suppliers, purchase orders, replenishment drafts — because write routes use `@write_roles_required`, defined as `WRITE_ROLES = ("admin", "manager")` in `app/security/roles.py`. An **admin** has manager rights plus the `/admin/*` area (9 blueprints: user management, backups, audit reports, notification center, log viewer, exports, user activity analytics, admin dashboard) and is subject to the 30-minute admin session timeout middleware.

Under that, `users.job_role` maps each user to one of ten hierarchy roles (`inventory_director`, `vp_operations`, `procurement_manager`, `procurement_buyer`, `procurement_coordinator`, `supplier_coordinator`, `warehouse_manager`, `receiving_associate`, `inventory_analyst`, `demand_planning_analyst`) with `ROLE_PERMISSIONS` and the `@permission_required("po.approve")` style checks. The legacy mapping `LEGACY_JOB_ROLE` ties admin→inventory_director, manager→procurement_manager, viewer→inventory_analyst. In demo data: `viewer/Viewer@123`, `manager/Manager@123`, `admin/Admin@123`.

**L2 · Why server-side checks even when the UI hides buttons?**
Because the client is untrusted: HTML/JS arrives in the user's browser and can be edited freely; the user can open DevTools, replay requests with `curl`, or change a hidden field. Hiding a button only prevents accidental clicking; it is not a security boundary. Every route therefore repeats the check on the server, and it does so before running the handler. For example the template renders “+ Add supplier” only for admin/manager (`{% if current_user.role in ['admin', 'manager'] %}`), but `suppliers_create` also carries `@login_required` and `@write_roles_required`; a viewer POSTing directly receives 403 → `errors/403.html`.

There is a test contract too: `tests/test_roles.py` asserts `client.post("/purchase-orders", data={"quantity": 5}).status_code == 403` for a viewer and that GET pages return 200. The same principle applies to the REST API: `/api/products` POST/PUT/DELETE are protected by `@login_required` + `@write_roles_required` + `@idempotent()`; the “hide buttons” idea would not protect them.

**L3 · What does admin session timeout middleware do, and where?**
In `create_app` (`app/__init__.py`) there is a `@app.before_request` hook named `_enforce_admin_session_timeout`. It runs for every request: if the path does not start with `/admin/`, or the current user is not an authenticated `admin`, it returns and does nothing. Otherwise it reads `session["admin_last_activity"]`; if present, parses the ISO timestamp (handling naive timestamps by treating them as UTC) and compares `now - last_activity` in UTC against `Config.ADMIN_SESSION_TIMEOUT_MINUTES` (default 30, env `ADMIN_SESSION_TIMEOUT_MINUTES`). If the elapsed time is greater than the limit, it removes `admin_last_activity` and calls `abort(403, description="Admin session expired. Please log in again.")`.

If within the window (or first admin request), it updates `session["admin_last_activity"] = now.isoformat()` — a sliding window: every admin request renews the 30 minutes, inactivity beyond 30 minutes expires it. The scope is the admin area only (not regular pages) — regular sessions are bounded by the browser-session cookie and server-side `user_sessions`. Tests in `tests/test_admin_session_timeout.py` / `test_admin_session_middleware.py` cover the behaviour. An important nuance: this is an application-level policy enforced on `/admin/*` routes; it depends on the Flask session cookie, so it is checked before the admin view runs.

**L4 · A manager calls `/admin/backup` POST with a valid session — what status and why?**
403 Forbidden. The admin backup routes live in `app/routes/admin/backup_routes.py`, registered with the URL prefix `/admin/...`, and their handlers are protected by `@login_required` plus an admin-only check (`@roles_required("admin")` / `admin_required`-style decorator using `roles_required("admin")` in `app/security/roles.py`). The manager is authenticated (`current_user.is_authenticated` true, valid session) but `current_user.role == "manager"` is not `"admin"`, so the decorator calls `abort(403)`; Flask renders `errors/403.html` with status 403. The `_enforce_admin_session_timeout` hook only applies to admin users, so it does not block the manager first — the 403 comes from the role check.

What if an admin's session had expired (no `/admin` activity for > 30 min)? Then the middleware would abort 403 first with “Admin session expired”. What if the request were anonymous? `@login_required` would redirect to `/auth/login?next=…` (302 for HTML; the API blueprint returns 401 JSON via the `unauthorized_handler` for `/api/*`). The examiner may ask why not 401: because the user is authenticated; 401 means “not authenticated”, 403 means “authenticated but not allowed”.

**L5 · `job_role` vs `role` vs `reporting_manager_id` — which grants permissions?**
Only `role` and the `ROLE_PERMISSIONS` map keyed by `job_role` grant permissions; `reporting_manager_id` never does. `users.role` (`admin/manager/viewer`, CHECK-constrained) is the coarse tier used by `roles_required`, `write_roles_required` and `permission_required` short-circuits — admins hold `"*"`. `users.job_role` (10 exposed values from `JOB_ROLES`, with `LEGACY_JOB_ROLE` fallback) resolves to a permission set through `user_permissions(user)`: e.g. `procurement_manager` gets `po.view, po.create, po.approve, supplier.view, supplier.manage, reports.review, report.submit, dashboard.view`; `receiving_associate` gets `stock.receive, warehouse.view, report.submit, dashboard.view`. `has_permission()` and `@permission_required(permission)` consult that set.

`reporting_manager_id` is explicitly documented in `app/security/roles.py`: it is an organisational relationship granting **visibility** into subordinate submissions, never permissions — the module comment says “Two separate concepts (do not conflate)”. So a user whose reporting manager is a director does not gain director permissions from that fact; the check is always role + job_role permissions. Also note: the coarse `role` check (`write_roles_required`) gates all current write routes regardless of job_role; the job_role permission layer is the finer-grained model (with `job_role_permissions` mirrored in a table for admin display).

---

## 15. CSRF and security

**L1 · What is CSRF?**
Cross-Site Request Forgery: a logged-in user visits an attacker’s page, which silently submits a form or sends a request to the legitimate site (e.g. `POST /suppliers/<id>/delete`) using the browser's stored cookies. The browser attaches the session cookie automatically, so the server sees an authenticated request from the victim even though the user never intended it. The attack relies on the browser’s trust in cookies; it does not need to read the cookie (SameSite/HttpOnly do not stop state-changing cross-site form posts in every case).

InventoryLogix defends with synchronizer tokens (Flask-WTF CSRFProtect) plus `SameSite=Lax` cookies. Any cross-site form POST lacks the correct per-session token and is rejected with 400. The same reasoning explains why GET requests must not mutate state (GET is considered safe; the app uses POST forms and POST→redirect→GET).

**L2 · How does Flask-WTF protect forms?**
`csrf = CSRFProtect()` in `app/extensions.py`, initialised with `csrf.init_app(app)` in `create_app`; it registers `before_request`/`after_request` hooks. On every unsafe method (POST, PUT, PATCH, DELETE) it looks for the token in `request.form["csrf_token"]` or the headers `X-CSRFToken`/`X-CSRF-Token` (AJAX). The token is bound to the Flask session (signed cookie) — `csrf_token()` in templates renders a hidden input, e.g. `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}" />` in every POST form. The extension compares the submitted token with the session-bound value using a constant-time compare and enforces `WTF_CSRF_TIME_LIMIT` (8 hours in config); a mismatch raises `CSRFError` → 400/bad request page.

In `TestingConfig` CSRF is disabled (`WTF_CSRF_ENABLED = False`) so the test client can POST without tokens; the test suite also has explicit CSRF tests (`tests/test_admin_csrf.py`) that enable it. For fetch calls the PO modal includes `headers: { 'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').content }`; `base.html` exposes that meta tag.

**L3 · Where is the CSP defined and what does it allow?**
`app/security/headers.py::init_security_headers` registers an `after_request` hook that sets, via `response.headers.setdefault("Content-Security-Policy", …)`:

```
default-src 'self';
img-src 'self' data: https:;
style-src 'self' 'unsafe-inline' https://fonts.googleapis.com;
font-src 'self' https://fonts.gstatic.com data:;
script-src 'self' 'nonce-<per-request nonce>';
connect-src 'self'
```

plus `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy: geolocation=(), microphone=(), camera=()`, and HSTS when `SESSION_COOKIE_SECURE` is enabled. The nonce is generated per request (`secrets.token_urlsafe(24)` in `_set_nonce`), exposed to templates as `csp_nonce` via a context processor; inline scripts use `<script nonce="{{ csp_nonce }}">` (landing page, charts) and static scripts are allowed from `'self'`.

What it blocks: any third-party script, any inline handler (`onclick`), any eval. What it allows: local scripts, fonts from Google, style attributes/inline styles (`'unsafe-inline'` in style-src), images from self/data/https, fetch/XHR only to same-origin (`connect-src 'self'`) — which is why `/api/...` calls work and CDN API calls would not. The `importmap` for Three.js points to the locally vendored `/static/js/vendor/three.module.js`, so no CDN script is needed (there is a test `test_no_cdn_script_tags` enforcing no CDN script references).

**L4 · A form POST from curl without token → response?**
Flask-WTF rejects the request with 400 before the view runs. Without a CSRF token in the form/header, `CSRFProtect` raises `CSRFError`, which the app maps (400 handler) to the 400 error page for HTML routes; the API blueprint returns an error response as well (the CSRF error is handled by the extension, not by the view). The POST does not execute, so no data is written. The same would happen for a cross-site attacker’s form: no valid token → 400.

If the request is from a script and you need to call a mutating API, you must first GET a page (or an endpoint) to obtain the token bound to your session cookie, then send `X-CSRFToken` with the POST; the Flask test client in tests lives with CSRF disabled only under `TestingConfig`, and API tests that enable CSRF exercise the real behaviour. A check worth mentioning: unauthenticated POST hits `@login_required` after CSRF — CSRF validation runs in `before_request`, before decorators — so a missing token is 400 even for anonymous requests, which is the safe order.

**L5 · Why is `'unsafe-inline'` allowed for style but not scripts?**
Styles cannot execute JavaScript (ignoring old CSS expressions in IE); the main risk of allowing inline styles is data exfiltration through CSS selectors/attribute values (e.g. `background: url(https://attacker/?leak)`), which is lower-severity than script execution. Inline styles are widely used in this app — chart libraries inject style attributes, templates use `style="--i:0"` and `style="margin-left:auto"`, and `style="display: none"` appears in modal markup — so the CSP allows `'unsafe-inline'` in `style-src` (along with Google Fonts styles) for pragmatism.

Scripts are different: allowing inline scripts (or event handlers) would defeat the XSS defence entirely — any injected HTML containing `<script>` or `onclick=` would run with the user’s session. That is why `script-src` has no `'unsafe-inline'`; instead it uses per-request nonces (`'nonce-…'`) plus `'self'`. This is also why inline handlers were migrated to data-attribute listeners in `main.js` (`data-confirm`, `data-modal-close`). For a stricter future policy: move inline style attributes into classes and adopt CSS-in-JS with nonces — **Proposed**.

---

## 16. Inventory management

**L1 · What is a SKU? Why unique?**
SKU (stock keeping unit) is the business identifier for a product in the catalogue — `products.sku` in InventoryLogix. It is a human-readable code (e.g. `BOS-GBH-226`, `SKU-DC-1035`), validated by `validate_sku` (uppercase after trimming, 2–50 chars matching `^[A-Z0-9][A-Z0-9\-_]{1,49}$`), stored in `VARCHAR(50)`. Uniqueness is enforced by a unique index (postgres live-index convention, `products_sku_live_key`/live index) so two products cannot share a SKU.

Why unique matters: reports and the warehouse join `fact_movement_daily` to `dim_product` on `sku`; users search/filter by SKU; ETL dimension merges use SKU as the natural key. Duplicate SKUs would double-count stock and break the SCD2 dimension. The application pre-checks with `ProductRepository.find_by_sku` (and the route checks seen SKUs within one supplier create) before insert, and the unique index is the final arbiter; a `UniqueViolation` is mapped to `ProductError("SKU already exists.")` (or 409 `DUPLICATE_SKU` in the API).

**L2 · Why isn’t `current_stock` editable on the product edit form?**
Because stock must change only through movements so that the ledger (movements) and the balance (products.current_stock) can never disagree. The design decision is written in code as DB-021: `sp_product_update` deliberately does not take or update `current_stock`, and `ProductService.validate_payload(..., is_update=True)` raises `ValidationError("current_stock cannot be updated directly. Use movement recording.")` if present. The product form has no stock field on edit (it has one only on create for an opening balance).

If stock were editable, someone could set 500 units with no reason, no date, no user, and no record in the ledger; stockouts and audits would be meaningless. With the movement-only rule, every change is a `movements` row (type, quantity, reference, notes, user, timestamp), the change from the trigger/audit log is attributable (via `app.current_user_id`), and corrections are recorded as ADJUSTMENT/IN/OUT with a reference like “stock count variance”. The dashboard, reports and long lists all read the stock that the movement procedure maintains atomically.

**L3 · Which code enforces the no-negative-stock rule and where exactly?**
Two layers. The application layer: `MovementService.record` in `app/services/movement_service.py` checks the type against `ALLOWED_TYPES`, checks quantity is a positive integer, loads the product, and pre-computes `new_stock` — for OUT it raises `MovementError("Stock-out would create a negative balance.")` if `new_stock - quantity < 0`, for ADJUSTMENT similarly if `new_stock + quantity < 0` — to give the user a friendly flash before hitting the DB. The DB is the authority: `sp_movement_record(p_product_id, p_type, p_quantity, …)` in `app/database/procedures.sql` runs `SELECT current_stock INTO v_stock FROM products WHERE id = p_product_id AND deleted_at IS NULL FOR UPDATE`, computes `v_delta` (`+p_quantity` for IN/RETURN/ADJUSTMENT, `-p_quantity` for OUT), and `IF v_stock + v_delta < 0 THEN RAISE EXCEPTION 'Insufficient stock: have %, need %', v_stock, p_quantity; END IF;` before inserting the movement and updating `products.current_stock`.

Additionally `trg_validate_movement` (trigger on movements) validates product FK and type and blocks negative stock at insert time. So the guarantee holds even if someone calls the procedure directly or a race occurs: the row lock serializes concurrent transactions, and the `RAISE` aborts the second one (its transaction is rolled back by `get_cursor`’s `except`). The service’s friendly message and the database’s hard error both exist because the service can give a nicer message while the procedure is the only correct guard against concurrency.

**L4 · Duplicate SKU codes exist in the system — how would you clean them?**
First identify them: `SELECT sku, COUNT(*), array_agg(id) FROM products WHERE deleted_at IS NULL GROUP BY sku HAVING COUNT(*) > 1;` (the schema currently prevents *live* duplicates via a unique index, so this can only happen in legacy data before the index or in soft-deleted rows). Then decide per group which row is canonical (most movements / most recent / the one referenced by POs and receipts) and keep it. For the other rows, check `movements` and `purchase_orders` references: because movement FKs are `ON DELETE RESTRICT`, hard-deleting would fail or lose history, so the safe step is a **soft delete** (`deleted_at = NOW()`), which the unique live-index convention allows and which removes the SKU from lists/reports while preserving history.

If both duplicates are genuinely active products (different warehouse/attributes), you must merge: re-point references (insert compensating movements or update references where safe) or keep both under renamed SKUs (e.g. append `-OLD`) and document the change in the audit log. Add a verification step (`GROUP BY sku HAVING COUNT(*)>1` should return zero) and a test/check that the unique live index exists (`uq suppliers` pattern; `products_sku_live_key`). Prevention is already in place: `ProductService.create` pre-check + unique index → `Duplicate key` mapped to a friendly error; the supplier-create flow checks duplicates within one submission too.

**L5 · Design “multi-location stock per product” migration.**
Today `products.warehouse` is a single warehouse string and `products.current_stock` is a single number: one product row belongs to one warehouse. A real multi-location model: create `product_stock(product_id INT REFERENCES products(id), warehouse_id INT REFERENCES warehouses(id) (or warehouse TEXT), qty INT NOT NULL DEFAULT 0 CHECK (qty >= 0), reorder_point INT, PRIMARY KEY (product_id, warehouse_id))`; add `warehouse_id`/`warehouse` to `movements`; `sp_movement_record` locks the `(product, warehouse)` row (`SELECT … FOR UPDATE`) and updates that location's qty; total stock becomes `SUM(qty)` across locations; reorder logic is per location (`reorder_point > current_stock_at_location + on_order_at_location`); the product's `warehouse` column becomes the default/preferred location or a multi-select in forms; the ETL `dim_warehouse`/facts keyed by warehouse already exist and would gain the (product, warehouse) grain.

Migration steps (safe, additive): (1) create the new table and backfill one row per existing product using its current warehouse and `current_stock`; (2) keep `products.current_stock` as a derived total (or a view) during transition so existing queries/reports still work; (3) update the procedures (`sp_movement_record`, `sp_product_list`, reorder candidates) to operate on the stock table; (4) switch the UI/API to location rows; (5) drop the old column after verification. This is **Proposed** — it is a meaningful redesign, not a small patch; the honest answer says what exists today (single-location per product row with a warehouse label) and what the target schema would look like.

---

## 17. Supplier management

**L1 · What fields make up a supplier record?**
`suppliers` in `app/database/schema.sql`: `id SERIAL PRIMARY KEY`, `name VARCHAR(150) NOT NULL`, `initials VARCHAR(10)`, `location VARCHAR(200)`, `lead_days INTEGER DEFAULT 0`, `spend_amount NUMERIC(12,2) DEFAULT 0`, `reliability NUMERIC(5,2) DEFAULT 90.0`, `tone VARCHAR(20) DEFAULT 'amber'`, `created_at TIMESTAMP DEFAULT NOW()`, plus the added `deleted_at TIMESTAMP` (soft delete). `initials` is derived on create from the first letters of the first two words of the name (`SupplierRepository.create`: `"".join(w[0] for w in name.split()[:2]).upper()[:2]`), used for the supplier card avatar.

Validation in `SupplierService.validate_payload`: name required 2–150 chars, location ≤ 100 chars, lead_days integer 0–365, spend_amount finite ≥ 0 up to the NUMERIC(12,2) ceiling, reliability finite 0–100, tone restricted to `amber|green|blue|ink` (added so an invalid tone can’t leak a DB DataError through the API). On the supplier page cards show initials, name, location, lead time text (`f"{lead_days} days"`), YTD spend formatted (`format_money_display`, e.g. ₹1.3L), active SKU count (from `sp_supplier_list_all` with a LEFT JOIN COUNT), and reliability %.

**L2 · How is supplier→product linked and what happens when a supplier is deleted?**
`products.supplier_id INTEGER REFERENCES suppliers(id) ON DELETE SET NULL` — a product may have zero or one supplier, and a supplier has many products (one-to-many). The supplier create form creates the supplier *and* at least one product in the same transaction (`SupplierService.create_with_products` → `SupplierRepository.create_with_products`: `sp_supplier_create` then `sp_product_create(... supplier_id)` per row inside one `get_cursor(commit=True)`), so a supplier row always starts with its products. The PO create modal filters the product dropdown by supplier via `GET /api/products/by-supplier/<id>` (`ProductRepository.find_by_supplier`, `WHERE supplier_id = %s AND deleted_at IS NULL`), and the server re-checks the product belongs to the chosen supplier.

Deleting a supplier in the UI is a **soft delete**: `POST /suppliers/<id>/delete` → `SupplierService.delete` → `SupplierRepository.delete` → `sp_supplier_delete` sets `deleted_at`. Lists (`sp_supplier_list_all`, `sp_supplier_find`) filter `deleted_at IS NULL`, and the PO board’s supplier dropdown now selects `WHERE deleted_at IS NULL`, so the supplier disappears from the UI. Historical purchase orders still reference the supplier row (FK intact) for reporting and receipts, and `ON DELETE SET NULL` on `products.supplier_id` only matters for a hard delete, which the app does not perform (`ON DELETE SET NULL` would clear product links; soft delete keeps them but the supplier is inactive). Existing POs keep their `supplier_id` and their history.

**L3 · Explain the unique supplier name enforcement and its race gap.**
Two mechanisms. The **database**: a partial unique index `uq_suppliers_name_live ON suppliers (name) WHERE deleted_at IS NULL` (`schema.sql`, parity with the Alembic revision `20261017_supplier_name_live_unique`) — exact-match uniqueness among active rows, so a name can be reused after the old supplier is soft-deleted. The **application**: `SupplierService.create_with_products` / `create` / `update` call `SupplierRepository.name_exists(name, exclude_id=…)` which runs `SELECT 1 FROM suppliers WHERE deleted_at IS NULL AND LOWER(BTRIM(name)) = LOWER(BTRIM(%s)) AND (%s::int IS NULL OR id <> %s::int) LIMIT 1` — **case-insensitive, trimmed** — and raise `SupplierError(f"A supplier named '{name}' already exists.")` before writing. `is_unique_violation` on insert is the backstop mapped to the same friendly message.

The race gap: because the DB index is case-**sensitive** (on `name`), two concurrent requests for `Acme` and `acme` can both pass the case-insensitive pre-check (neither sees the other’s uncommitted insert), and both inserts succeed since the exact values differ — leaving two suppliers whose names differ only by case. The exact-same-name race is covered by the unique index (the loser gets `UniqueViolation` → mapped error). Closing the case-variant race requires a DB index on `LOWER(name)` (expression index, partial `WHERE deleted_at IS NULL`) — **Proposed** (DDL change across environments). The code comment in the service states this honestly: the pre-check gives the friendly error, the exact-match index backstops identical-name races; case-variant races are not covered.

**L4 · Creating a supplier fails on the second product row — what is persisted?**
Nothing is persisted. The route `suppliers_create` (`app/routes/ui.py`) validates the supplier payload and every product payload (SKU validation, duplicate SKU against the DB and against earlier rows in the same request via a `seen_skus` set, max 20 rows) **before** any write. Then it calls `SupplierService.create_with_products(supplier_payload, product_payloads)` → `SupplierRepository.create_with_products`, which opens one `with get_cursor(commit=True) as cur:` and executes `sp_supplier_create` followed by `sp_product_create` for each product on the *same* cursor/transaction.

If the second `sp_product_create` fails (a unique violation on SKU, a CHECK error, a RAISE from the DB, a DataError from an oversized value), the exception propagates out of the `get_cursor` `yield`; the `except` block in `get_cursor` rolls back the whole transaction (supplier + first product), so neither row survives, closes the cursor and returns the connection to the pool. The service maps unique violations to `SupplierError("That supplier or one of its product SKUs already exists.")`; the route catches `ValueError` (base of `SupplierError`/`ProductError`) and flashes the message, then redirects back to `/suppliers`. Verified by `tests/test_form_endpoints.py::test_supplier_create_invalid_product_creates_nothing`, which posts a supplier whose second row duplicates an existing SKU and asserts 0 supplier rows and 1 product row. If an unexpected exception occurs, the route logs `logger.exception` and flashes a generic message instead of leaking DB internals.

**L5 · Supplier renamed/merged — what happens to historical POs?**
Purchase orders reference `suppliers.id` (FK `supplier_id`), not the name, so a supplier update (`sp_supplier_update` via `SupplierService.update`, which validates and checks `name_exists(..., exclude_id=supplier_id)` for uniqueness) changes the display name everywhere for that id — the PO rows still point to the same supplier and will now show the new name in joins/reports. That is good for a simple rename (history stays linked), but it also means historical documents lose the old display name — there is no SCD2 history on `suppliers` as the *transactional* source; the warehouse `dim_supplier_scd`/`dim_supplier` ETL does track supplier attributes over days for reporting.

For a **merge** (two supplier rows become one), the procedure is manual and must respect FKs: re-point `purchase_orders.supplier_id` and `products.supplier_id` from the duplicate supplier to the canonical one (in a transaction), then soft-delete the duplicate (`sp_supplier_delete`) — its history is preserved through the reassigned POs (which keep their numbers, receipts and audit rows; audit_log keeps the old name in its JSON context). Because suppliers have no unique history table in the transactional DB, if the business needs “what was the supplier called at PO time?” you should snapshot the supplier name on the PO or rely on `dim_supplier_scd` (SCD Type 2) — **Proposed** for exact historical naming. No supplier-edit route is exposed in the current UI (`/suppliers` has create + delete only); the service method exists (`SupplierService.update`) for future use/tests.

## 18. Purchase order management

**L1 · List the PO statuses and the allowed transitions.**
`purchase_orders.status` has a CHECK constraint with five values: `draft`, `approved`, `in_transit`, `received`, `cancelled`. The allowed transitions are enforced in `sp_po_transition` (`app/database/procedures.sql`) and mirrored in `POService.validate_payload` for the create form (which only accepts `draft` or `approved`, anything else defaults to `draft` in the UI route, per the DB-026 whitelist). The state machine: `draft → approved` or `draft → cancelled`; `approved → in_transit` or `approved → cancelled`; `in_transit → received` or `in_transit → cancelled`. `received` and `cancelled` are terminal. Re-applying the same status (`po.status = p_new_status`) returns immediately — the transition is idempotent.

Any other jump raises `RAISE EXCEPTION 'Invalid PO transition: % -> %'`. The procedure first `SELECT * INTO po FROM purchase_orders WHERE id = p_id AND deleted_at IS NULL FOR UPDATE` (locks the PO row), then validates the edge, then applies the side effects: `draft→approved` adds `po.quantity` to `products.on_order`; `approved/in_transit→cancelled` subtracts `quantity - COALESCE(received_quantity, 0)` via `GREATEST(on_order - …, 0)` (a draft cancel touches nothing); `in_transit→received` records the goods receipt and the stock movement. `POService.receive` has an extra guard that receiving only works from `in_transit` and quantity ≤ outstanding. The UI shows the status selects and the Receive button only on in-transit POs.

**L2 · Why is `on_order` increased only on approval, not on draft creation?**
`on_order` represents committed incoming stock that covers demand until goods arrive; a draft PO is not yet an order — it may be edited, abandoned, or deleted and the supplier may never be contacted. Counting drafts would inflate coverage and silence reorder alerts for stock that is not actually coming. So the create (`sp_po_create`) only inserts the row with its `quantity`, `received_quantity` default 0 and status; the stock commitment is applied when the manager approves (`sp_po_transition`: `UPDATE products SET on_order = on_order + po.quantity WHERE id = po.product_id`).

The reorder logic depends on this semantics: candidates are `reorder_point > current_stock + on_order`; approving a PO raises `on_order` and the product can drop out of the alert list even before stock moves, because the gap is now covered. Cancelling an approved/in-transit PO releases only the *unreceived* remainder (`quantity - received_quantity`) so partial receipts handled correctly (a cancel after receiving part leaves the received stock and releases only the rest). Receiving a PO moves the quantity from `on_order` into `current_stock` through `sp_movement_record` (IN movement) and records the receipt. A draft cancel must not steal another PO’s contribution — the procedure checks `IF po.status IN ('approved','in_transit')` before subtracting. This exact logic is the kind of database detail an external examiner will probe.

**L3 · What does receiving a PO actually write?**
`POST /purchase-orders/<id>/receive` → `POService.receive` (`app/services/po_service.py`): it validates quantity positive, the PO exists, `po.status == 'in_transit'` (else `Invalid PO transition`), and `quantity <= outstanding` where `outstanding = po.quantity - (po.received_quantity or 0)`. Then the repository/procedure path (`sp_po_transition` with status `received`, received quantity, received_by user, notes, location, idempotency key) runs inside one transaction.

The procedure on `in_transit → received` computes `v_receive_qty = COALESCE(p_received_quantity, po.quantity)`, inserts a `goods_receipts` row for the PO (`sp_goods_receipt_create` is also exposed for the receipts list), updates the PO's `received_quantity` and status, inserts a stock IN movement for the product (which updates `products.current_stock` with the row lock and negative guard), adjusts `on_order` (the received quantity leaves the open commitment), and logs audit via triggers. The receipts appear in the board's “Receipt history” (`sp_goods_receipt_list`) and as IN rows in the movement ledger. Partial receipts: `received_quantity` accumulates across multiple receives and the PO stays in_transit until the remainder is received (or gets cancelled). The UI hides the receive form for any status other than in_transit.

**L4 · Approve the same PO twice concurrently — outcome?**
Two managers click Approve on the same draft. Both requests call `sp_po_transition(po_id, 'approved')`. The procedure starts with `SELECT * INTO po FROM purchase_orders WHERE id = p_id … FOR UPDATE` — the row lock serialises them. The first transaction sees `status = 'draft'`, passes the edge check `draft→approved`, executes `UPDATE products SET on_order = on_order + po.quantity`, updates the PO status to approved and commits. The second transaction then acquires the lock and re-reads the row (READ COMMITTED gives the committed version): `po.status` is now `'approved'` and `p_new_status` is `'approved'` → `IF po.status = p_new_status THEN RETURN;` (idempotent re-apply) — no second `on_order` increment, no error. The UI deduplicates clicks via `main.js`’s submit guard and the route is decorated `@idempotent()`, but the real correctness comes from this procedure logic + row lock.

If one manager clicks Approve and another clicks Cancel at the same time, the first commit wins and the second sees the new status: cancel after approve subtracts the unreceived remainder (fine); cancel was processed when still draft (no `on_order` change); or approve after cancel raises “Invalid PO transition: cancelled -> approved” (terminal state). If a manager calls the receive button on an `in_transit` PO twice, the first receive advances `received_quantity`; the second is allowed only if there is still outstanding, otherwise rejected (`Receive quantity X exceeds outstanding Y`), and a double-receive with the same idempotency key replays the stored redirect instead of double-posting. This is the kind of concurrency answer that earns marks because it names the lock, the isolation behaviour and the idempotent early return.

**L5 · Partial receipt then cancel: compute on_order and stock.**
Suppose a PO has `quantity = 100`, `unit_cost = 10`, created as draft, approved (`on_order += 100` → `on_order = 100`), moved to in_transit, then 40 units received. The receive transition in `sp_po_transition` does four things: creates the goods receipt via `sp_goods_receipt_create`, adds `v_receive_qty = 40` to `received_quantity` (so `received_quantity = 40`), posts the stock IN through `sp_movement_record` (`current_stock += 40`), and decrements `on_order` by `v_receive_qty` (`on_order = GREATEST(100 - 40, 0) = 60`). Stock effect: the 40 received units remain in `current_stock` (they can never be “un-received”); the movement ledger contains the IN of 40; the goods receipt row stays for audit. A later cancel of this `in_transit` PO hits the cancel branch, which releases the unreceived remainder `quantity - COALESCE(received_quantity, 0) = 100 − 40 = 60` via `GREATEST(on_order - 60, 0)` → `on_order = 0`, so no open commitment remains for the 60 units that will never arrive. The product may now re-enter reorder alerts if `current_stock <= reorder_point` and no other approved/in-transit PO exists.

If the PO was cancelled while still `draft` (before approval), `on_order` was never incremented, so the cancel branch does nothing (`IF po.status IN ('approved','in_transit')` guard) — no underflow of another PO’s commitment; if `approved` with no receipt, the cancel releases the full quantity; if `in_transit` with 100 received (fully received) the PO would have been `received`, not `in_transit`, so cancel is not allowed. The invariant that the branch protects is: `on_order` always equals the sum of `quantity - received_quantity` over `approved` and `in_transit` POs. This was verified in data-rebuild checks in this project as well (0 on-order mismatches).

---

## 19. Inventory movement

**L1 · Four movement types and their effect.**
`movements_type_chk` and `MovementService.ALLOWED_TYPES` define `IN`, `OUT`, `ADJUSTMENT`, `RETURN`. In `sp_movement_record`, `IF p_type IN ('IN', 'RETURN', 'ADJUSTMENT') THEN v_delta := p_quantity; ELSIF p_type = 'OUT' THEN v_delta := -p_quantity; ELSE RAISE EXCEPTION 'Invalid movement type %'`. So IN, RETURN and ADJUSTMENT add the quantity to `current_stock`; OUT subtracts it. Quantity must be a positive integer (`MovementService.record` rejects `<= 0`; the procedure checks the resulting stock not negative). The UI forms (`movement_form.html`) offer these types and an optional reference and notes; a goods receipt creates IN movements through `sp_po_transition`, and opening stock in seed data was entered as IN movements.

The important nuance for the viva: ADJUSTMENT is additive in this implementation (no direction flag), so a stock *decrease* correction must be recorded as an `OUT` with a reference like “stock count variance” — mention this as a known limitation and the design alternative (e.g. a `direction` column or signed quantity) if asked. RETURN is treated like IN (customer/buyer returns add stock). Every movement writes a row in `movements` and updates `products.current_stock` in the same transaction; triggers write the audit log.

**L2 · How is a movement linked to the user?**
`movements.user_id INTEGER REFERENCES users(id) ON DELETE RESTRICT` — the column stores who recorded it (nullable for system seeding). `MovementService.record` passes `user_id` through to `MovementRepository.record` → `sp_movement_record(…, p_user_id)`. In addition, the audit attribution uses the transaction-local GUC: `get_cursor` runs `SELECT set_config('app.current_user_id', %s, true)` with `g.user_id` (set in the `_set_current_user_id` before_request hook from `current_user.id`) before any query. The trigger functions call `current_app_user_id()` (which reads that GUC) to stamp `audit_log.user_id` for changes such as `trg_log_movement_create` and `trg_log_product_change`. This way even triggers fired by procedures (PO receive, seed) attribute the change to the authenticated user of the request.

The movement ledger page `/movements` (`movement_ledger.html`, `sp_movement_list`) joins users to show the username column, and filters include user; `MovementService.list_movements` validates sort fields/order and pages with `sp_movement_list`. Audit rows in `audit_log` record actions with user, target, IP (via `AuditRepository.record`). Because FKs are `ON DELETE RESTRICT`, a user with movements cannot be hard-deleted (users are deactivated with `is_active`).

**L3 · Show how audit attribution works in a trigger.**
`get_cursor` (app/database/connection.py) sets a custom PostgreSQL GUC per transaction: after checking out the connection it executes `SELECT set_config('app.current_user_id', %s, true)` with `str(g.user_id)` (or empty string for anonymous); the third argument `true` makes it transaction-local (`SET LOCAL`-like, reset on commit/rollback), and `set_config` is used because `SET LOCAL` does not work for custom GUCs. The before_request hook `_set_current_user_id` in `create_app` populates `g.user_id` from `current_user.id` when authenticated.

In `app/database/triggers.sql`, the function `current_app_user_id()` returns `NULLIF(current_setting('app.current_user_id', true), '')::int`. The audit trigger functions (e.g. `trg_log_movement_create()`, `trg_log_product_change()`, `trg_log_po_change()`) fire `AFTER INSERT/UPDATE` on the operational tables and insert into `audit_log` with `user_id = current_app_user_id()`, action name, target type/id, old/new JSON context, and timestamp. So an INSERT into `movements` performed by `sp_movement_record` from a manager session gets a `user.login`-style audit row attributed to that manager; a direct DB client without the GUC would record `user_id = NULL` (honest limitation). The tests `tests/test_audit_attribution.py` verify attribution through the app path.

**L4 · Can `current_stock` and movement history ever disagree?**
In normal operation, no: `sp_movement_record` computes the delta, inserts the movement row and updates `products.current_stock` inside the *same* procedure call/transaction, and the `stock` update is not exposed anywhere else in the UI (the product update procedure omits stock; `sp_product_set_stock` exists only as an internal/utility path used by seeding or admin scripts). If the transaction aborts (negative stock, constraint, timeout), both the movement and the stock update roll back together. Cache values may be briefly stale (TTL) but the source rows are consistent. Similarly `sp_po_transition` posts the goods receipt and the stock IN together.

Disagreement can only come from outside the normal paths: manual SQL (`UPDATE products SET current_stock = …`), a seed/rebuild script, or a bug in a new procedure that updates stock without inserting a movement. To detect it: compare `products.current_stock` against the sum of movement deltas (`SUM(CASE WHEN type='OUT' THEN -quantity ELSE quantity END)`) — the data-rebuild validation in this project ran such checks and found zero mismatches; a periodic reconciliation query/test is a good **Proposed** monitor. The design principle to state: the ledger is the source of truth; the stock column is a materialised balance maintained atomically by the same transaction.

**L5 · Why is ADJUSTMENT additive only, and how would you support decrease?**
In `sp_movement_record`, `IF p_type IN ('IN', 'RETURN', 'ADJUSTMENT') THEN v_delta := p_quantity; ELSIF p_type = 'OUT' THEN v_delta := -p_quantity;` — ADJUSTMENT is grouped with IN. `MovementService.record` rejects quantities `<= 0`, so the API cannot express a negative adjustment; the CHECK constraint doesn’t use a sign either. This is a design simplification: the system only stores positive quantities and derives direction from type; adding a direction to ADJUSTMENT would complicate the positive-quantity validation and the UI (two fields or signed input).

Supporting negative adjustments: (1) a signed quantity convention (`ADJUSTMENT` accepts negative p_quantity and `v_delta := p_quantity`) with validation allowing non-zero; (2) or an extra column `adjustment_direction` (INCREASE/DECREASE) / a second type `ADJUSTMENT_DECREASE` in the CHECK constraint and `ALLOWED_TYPES`; then the delta mapping changes and the negative-stock guard still applies. Today the workaround is an OUT with reference “stock count variance” (it appears as OUT in reports, which is semantically different from an adjustment). Mention what you would update: the procedure’s delta branch, the CHECK constraint, `MovementService.ALLOWED_TYPES`, the form select, and the reporting `SUM(CASE ...)` logic — a good example of how one rule spans SQL, Python and UI.

---

## 20. Reorder management

**L1 · Reorder point vs safety stock.**
The **reorder point** is the stock level at which a replenishment should be triggered — stored as `products.reorder_point` (integer). In InventoryLogix it is the primary alert trigger: candidates have `reorder_point > 0 AND reorder_point > current_stock + on_order` (or the dashboard form `current_stock <= reorder_point AND on_order <= 0`). **Safety stock** is extra buffer held to absorb demand/lead-time variability, usually added to the expected demand during lead time: `reorder_point = avg_daily_demand * lead_days + safety_stock` (that helper exists as `calculate_reorder_point` in `app/utils/helpers.py`).

In this project the reorder point is a stored field (manually set on the product form), and safety stock appears as an optional parameter in `ReplenishmentService.calculate_replenishment_qty` (the suggested quantity can be raised to `deficit + safety_stock`); it is not a separate column. The distinction to state: reorder point answers “at what level do I trigger?”, safety stock answers “how much buffer do I hold beyond expected demand?” — one is a trigger, the other a cushion; the EOQ formula uses holding cost (which includes the cost of carrying that safety stock).

**L2 · Write the deficit formula and explain each term.**
`deficit = max(0, reorder_point - (current_stock + on_order))` in `ReplenishmentService.calculate_replenishment_qty` (`app/services/replenishment_service.py`). `reorder_point` is the threshold; `current_stock` is on-hand quantity (`products.current_stock`); `on_order` is the quantity already committed by approved or in-transit purchase orders (`products.on_order`, maintained by `sp_po_transition`); the sum `current_stock + on_order` is the projected available supply. If that projection is already above the reorder point, the deficit is 0 and the function returns `None` (no suggestion) — hence `max(0, …)`.

Why `on_order` matters: without it every alert would keep firing after a manager ordered, causing duplicate orders; with it the alert clears until goods arrive or the PO is cancelled (cancel releases the unreceived remainder from `on_order`). This formula is mirrored in the SQL candidate filter (`reorder_point > COALESCE(current_stock,0) + COALESCE(on_order,0)`) and there is a test `test_candidate_total_matches_rows` asserting the SQL predicate matches the Python deficit check so the list and the count can never disagree.

**L3 · Explain `max(EOQ, deficit)` with a numeric example.**
`ReplenishmentService.calculate_replenishment_qty` computes the deficit first, then `eoq = calculate_eoq(demand, ordering_cost, holding_cost)`, and sets `suggested_qty = max(eoq, deficit)` (with a safety-stock adjustment, rounding, and a minimum of 1). The rule reads: order at least enough to close the immediate gap to the reorder point (deficit), but if the economic order quantity is larger, order the EOQ so you don’t pay ordering costs too frequently.

Example: `reorder_point = 31`, `current_stock = 16`, `on_order = 0`, so `deficit = max(0, 31 - 16) = 15`. With D = 41/yr, S = 769.25, H = 1680.15, `EOQ = sqrt(2*41*769.25 / 1680.15) = sqrt(37.54) ≈ 6.13` → the suggestion is `max(6.13, 15) = 15` (the deficit wins; ordering only ~6 would still leave the product below its reorder point). Conversely, if the deficit were 2 and EOQ 20, the suggestion would be 20 — ordering 2 every few days would be wasteful in ordering cost; EOQ batches it. This is exactly the “optimization vs reactive” behaviour the project claims.

**L4 · Reorder alert fires but on_order > 0 — should it alert?**
No. The alert condition deliberately includes `on_order`: the candidate SQL is `reorder_point > (current_stock + on_order)` and the dashboard count is `current_stock <= reorder_point AND on_order <= 0`. If an approved or in-transit purchase order already covers the gap, the product is not short — it has supply committed; re-firing would invite duplicate POs (the very problem the on-order field exists to solve). When `on_order` makes the projected supply exceed the reorder point, the product leaves the alert list; if the PO is cancelled or shrinks, `on_order` decreases and it re-enters.

Edge cases: a **draft** PO does not increment `on_order` (only approval does per `sp_po_transition`), so a draft does not suppress the alert — intentional, because drafts are not yet commitments; a partial receipt increases `current_stock` while `received_quantity` advances and the remaining open quantity stays in `on_order`, so the alert stays suppressed until fully covered; `on_order` never goes negative (`GREATEST(on_order - …, 0)` on cancel). If the examiner pushes “what if the supplier is late?” — `on_order` still counts the quantity regardless of ETA, which is a policy choice; a future improvement is to weight by ETA/lead time (**Proposed**).

**L5 · How would you automate daily checks?**
The alert list is computed on read (query + cache TTL 180 s for replenishment alerts), so “daily checks” means a scheduled job that (a) evaluates `get_reorder_candidates` and (b) notifies someone. The repository already has the building blocks: `job_queue` table + `app/worker.py` polling worker (`JOB_QUEUE_ENABLED`), `notification_service`/`notifications` table, and `alert_notifier.py` (email/Slack/webhook channels). The job would compute candidates and either raise notifications (`notifications` rows visible at `/notifications`) or create draft POs via `ReplenishmentService.create_draft_po_from_replenishment` (which rejects duplicate drafts per product and requires a supplier on the product).

Design points to mention: idempotency (do not notify twice for the same deficit — dedupe by product+date, similar to `_maybe_create_system_alert` dedup), timeouts/retries (job queue has attempts and stale requeue), and observability (job failure → `model_monitoring_alerts`). This is **Proposed**: no scheduled reorder job exists today — only the manual “auto-draft” buttons and the page-computed alerts. The honest answer distinguishes “the alerts are available on demand” from “automated scheduling is not implemented”.

---

## 21. EOQ

**L1 · Write the formula and define D, S, H.**
`EOQ = sqrt(2·D·S / H)`, where **D** is annual demand in units per year (`products.demand_rate`), **S** is the fixed cost of placing one order in rupees (`products.ordering_cost`), and **H** is the annual holding (carrying) cost per unit in rupees per unit per year (`products.holding_cost`). The formula is implemented in `app/utils/helpers.py::calculate_eoq(demand, ordering_cost, holding_cost)` returning `math.sqrt((2 * demand * ordering_cost) / holding_cost)` after guards (returns `None` when inputs are missing, `demand <= 0`, `ordering_cost < 0`, or `holding_cost <= 0`).
The related helper `calculate_total_cost(D, S, H, Q)` returns `(D/Q)*S + (Q/2)*H`, i.e. total annual ordering cost plus annual holding cost at order quantity Q. `EOQService.per_product_table()` uses both to build the per-product EOQ table shown on `/eoq-calculator`, and the product form enforces the EOQ trio (`demand_rate`, `ordering_cost`, `holding_cost`) all-or-none: fill one, fill all three.

**L2 · Why does EOQ minimise total cost?**
The total annual relevant cost at order quantity Q is `TC(Q) = (D/Q)·S + (Q/2)·H`: annual ordering cost is (orders per year = D/Q) × S, and average inventory is Q/2 so annual holding cost is (Q/2) × H. As Q grows, ordering cost falls (fewer orders) but holding cost rises (more stock on average) — the two curves cross at the minimum of their sum. Differentiating `TC(Q) = D·S/Q + Q·H/2` gives `dTC/dQ = -D·S/Q² + H/2`; setting it to 0 gives `Q² = 2DS/H`, i.e. `Q* = sqrt(2DS/H)`. At Q*, ordering cost equals holding cost (a useful sanity check).

This is why the dashboard can compute an “AI savings” figure: for each product it compares the annual cost of the simple policy “order monthly” (`D/12` per order → `(D/(D/12))·S + (D/24)·H = 12S + (D/24)H`) against the EOQ-optimal annual cost, and sums positive differences (`ai_savings` in `app/routes/ui.py`). The formula is the classic Wilson/Harris EOQ model; it is optimisation by calculus, not machine learning.

**L3 · Show the Python guards for invalid input.**
`calculate_eoq` in `app/utils/helpers.py`:

```python
def calculate_eoq(demand, ordering_cost, holding_cost):
    if not demand or not ordering_cost or not holding_cost:
        return None
    if demand <= 0 or ordering_cost < 0 or holding_cost <= 0:
        return None
    return math.sqrt((2 * demand * ordering_cost) / holding_cost)
```

The first guard treats missing/zero values as “not computable” (`None`), because `float(None)` would raise `TypeError` and `H=0` would raise `ZeroDivisionError`; note `S=0` also returns `None` via the falsy check (an order with zero cost does not yield a meaningful finite EOQ). The second guard rejects negative numbers and `H<=0`, and `D<=0` (zero demand means no orders). The validation layer adds stricter input checks before data reaches these helpers: `validate_positive_number` in `app/security/validators.py` rejects non-numeric (`ValueError`/`TypeError` → `ValidationError`), non-finite (`NaN`/`inf`), negative and oversized values (above `NUMERIC(12,2)` ceiling), and `ProductService.validate_payload` enforces the EOQ trio all-or-none.

The distinction to mention: helper guards protect the formula, service/validator guards give user-facing messages for form input, and the database columns (`NUMERIC(12,2)`) bound storage. There are unit tests for these helpers in `tests/test_services.py`/`test_eoq*` style files; the expected value for D=1000, S=500, H=10 is `sqrt(100000) ≈ 316.2278`, rounded for display in `EOQService` (`round(eoq)` → 316).

**L4 · D doubles, what happens to Q*?**
Since `Q* = sqrt(2DS/H)`, `Q*` is proportional to the square root of D: if demand doubles, `Q*` is multiplied by `sqrt(2) ≈ 1.414`, a 41.4% increase in order quantity, not 100%. The intuition is the trade-off: with twice the demand you need more stock, but holding cost grows with Q so you do not double the quantity — orders per year (`D/Q*`) increase by `sqrt(2)` as well, and the total cost increases by `sqrt(2)` (both costs scale with `sqrt(D)`). Similarly, Q* is proportional to `sqrt(S)` (changes in ordering cost matter less than proportional) and inversely proportional to `sqrt(H)` (holding cost doubles → Q* shrinks by ~29%).

Example with the project numbers: D=41, S=769.25, H=1680.15 → Q*≈6.13. Doubling D to 82 → Q* = 6.13×1.414 ≈ 8.67. The `EOQService.sensitivity_surface(demand, ordering_cost, holding_cost)` builds a grid varying D by (0.5, 0.75, 1.0, 1.25, 1.5) and S by (0.5, 1, 1.5, 2) and computes the total cost for each pair — that is exactly the sensitivity analysis this question is testing.

**L5 · EOQ says 300 but reorder point deficit is 50 — what does your system suggest and why?**
It suggests **300** (`max(EOQ, deficit)` = `max(300, 50)`), by `ReplenishmentService.calculate_replenishment_qty`. The reasoning: the immediate gap to reach the reorder point is 50 units, which is the minimum that restores coverage; but ordering only 50 when the economic order quantity is 300 means placing six small orders (at S each) instead of one, spending far more on ordering costs than the holding cost of the extra 250 units. The EOQ balances the two costs; `max(EOQ, deficit)` ensures both rules are satisfied — never below the deficit, never below the economic quantity.

When would the deficit win? When the deficit is larger than EOQ (e.g. stock has been depleted far below the reorder point, or EOQ is small because demand is low), then `max` returns the deficit, because you must order at least enough to cover the shortfall; the code then optionally adds safety stock (`max(suggested_qty, deficit + safety_stock)`), rounds and enforces minimum 1. If EOQ is `None` (missing demand/cost inputs), the code falls back to the deficit (look at `if not eoq: …` in the service — the suggestion still works without cost data). So the answer covers both the formula and the guard path.

## 22. Dashboard and data visualization

**L1 · What is a KPI? Name 3 on your dashboard.**
A KPI (key performance indicator) is a headline metric that measures how the operation is doing against a target or a previous period. On `/` (`dashboard.html`, built by `ui.dashboard`) the verified KPIs include: **inventory value** — `SUM(current_stock * unit_price)` over active products, shown as a rupee amount with the `inv_delta_pct` versus the previous month; **reorder risk** — the count of products at or below their reorder point with no open order (`current_stock <= reorder_point AND on_order <= 0`), split into critical and warning using the configurable thresholds (`SettingsService.threshold_pcts`); **units moved today** — `SUM(quantity)` of movements created today, shown with the delta against the 30-day daily average (`daily_avg_units`); and **stock health %** — healthy products divided by total SKUs (`(total_skus - reorder_count) / total_skus * 100`). There is also **AI savings (YTD)** (`ai_savings`, computed in Python from EOQ vs monthly ordering), open POs, ABC analysis, stock turnover by category and slow movers.

Each KPI has a data source you should be able to cite: SQL aggregates for inventory value, reorder counts, units today, category mix, top demand, turnover and slow movers; Python for stock-health percentage and `ai_savings`. They are computed in `_build()` inside `ui.dashboard` and cached by `dashboard_cache` (TTL 300 s) keyed by `dashboard:YYYY-MM-DD`; the template renders them as cards and charts. Knowing which is SQL and which is Python shows you actually wrote it.

**L2 · How does data reach Chart.js in your page?**
The path is: PostgreSQL aggregate query → Python list/dicts → Jinja2 renders the data into the page (as a `data-*` attribute or inline JSON inside a nonce’d script) → JavaScript reads it and calls Chart.js (or Plotly) to draw the canvas/SVG. For example the dashboard’s 12-month series and categories are passed into the template context by `ui.dashboard` and embedded for the chart script; the landing page embeds `data-series="{{ stats.series|tojson }}"` on `#trendChart` (an inline SVG path drawn by JS), and reports/warehouse pages render canvas elements that `dashboard-3d.js`/report scripts fill from data attributes. The chart script runs after DOM load, reads the JSON (already safe because Jinja escaped it and the `tojson` filter escapes `<`), creates the chart, and Chart.js draws on a `<canvas>` (2D context).

Because the CSP allows scripts only from `'self'` plus the request nonce, the chart initialisation scripts are either external files under `static/js` or inline blocks with `nonce="{{ csp_nonce }}"`. Data values pass through `json_safe()` on the Python side (converting `Decimal`/`date` to JSON-safe primitives) before being embedded or returned by the API (`/api/dashboard/live`). Charts are redrawn only on page load (server-driven data); any future live update would fetch JSON and call `chart.update()` or `destroy()` + recreate.

**L3 · Which KPIs come from SQL aggregation vs Python computation?**
SQL-computed in `ui.dashboard._build()`: `total_skus`, `inventory_value` with `inventory_value` = `COALESCE(SUM(current_stock * unit_price),0)`, `reorder_count`, `critical`/`warning` counts using `FILTER (WHERE …)` and the threshold parameters, `units_today` (`SUM(quantity)` where `created_at::date = %s`), `daily_avg_units` (average of daily sums over the previous 30 days excluding today), the previous-month inventory delta (`inv_delta_pct` via a subquery summing last month's OUT movements), category mix (`GROUP BY category ORDER BY cnt DESC`), slow movers (products whose latest movement is oldest), stock turnover by category (`cogs / avg inventory`), ABC rows ranked by inventory value, and `open_pos` from purchase orders. SQL is the right place for these because it aggregates at the source without shipping rows to Python.

Python-computed: `stock_health = round((total_skus - reorder_count) / max(total_skus,1) * 100)`, the units delta percentage (`(units_today - daily_avg_units)/daily_avg_units*100`), the ABC class labels computed from the cumulative value share in the loop over `abc_rows`, `format_money_display()` formatting (₹1.3L / ₹1.7Cr), and `ai_savings` — the loop that computes `manual_cost` (order monthly: `(D/(D/12))*S + ((D/12)/2)*H`) vs `eoq_cost` (`(D/Q)*S + (Q/2)*H` using `math.sqrt(2DS/H)`) and sums `max(manual_cost - eoq_cost, 0)`. This split matters because EOQ needs per-product arithmetic with guards (`H>0`, exceptions) which is simpler in Python, while set aggregation belongs in SQL.

**L4 · Dashboard numbers look stale after a movement — why might that happen and how to verify?**
The dashboard context is cached for 300 s under key `dashboard:YYYY-MM-DD` in `dashboard_cache`, and product/list/report values sit in other `CacheProxy` caches (products 300 s, reports 3600 s, api 120 s, eoq 600 s). After a write, the route calls the matching `cache_bust_*` helper (`cache_bust_movements()` for a movement, which invalidates products, dashboard keys prefixed `dashboard:`, reports, global, `movements` API, eoq and replenishment caches). So stale numbers mean either (a) the TTL window before a scheduled write that didn’t call the bust (a code path missing its `cache_bust_*` call, or a direct DB script), or (b) a second process holding its own cache (would require multiple workers; currently one), or (c) the page was rendered from a browser cache (less likely for HTML).

How to verify: reproduce the write and read the cache module directly in a shell/test — call `products_cache.get("products:…")`/`dashboard_cache.get("dashboard:…")` before and after the mutation; check the mutation route contains the right `cache_bust_*` call (search `app/routes/ui.py`/`api.py` for the function name); inspect the SQL query result directly (`psql` or a `get_cursor` snippet) to confirm the DB value is updated; check that `make_key` prefixes match the invalidation prefix (a key without prefix won’t be cleared by `invalidate("dashboard:")`). Fix: add the missing bust or invalidate the exact key; there is a cache test (`tests/test_cache.py`) for the invalidation semantics and regression tests for busts.

**L5 · How would you add a “reorder forecast” chart without breaking the single worker?**
A forecast needs history + a model + a schedule; none of it should run on the request path of the single worker. **Proposed design:** (1) add a job in `job_queue` (the existing table + `app/worker.py` polling worker, `JOB_QUEUE_ENABLED`) that nightly reads `fact_movement_daily` (daily per product/warehouse series already built by ETL), fits a simple forecast (moving average / exponential smoothing first, then Prophet/ARIMA if data supports it), writes results into a new table `demand_forecast(sku, forecast_date, qty, model, created_at)`; (2) the dashboard route reads the latest forecast rows from a small cached query (e.g. `forecast_cache` or reuse `dashboard_cache`), so the request is a fast SELECT; (3) the chart is rendered from those rows like any other series (Jinja data attribute + Chart.js line); (4) guard it behind the existing ETL/warehouse health and a fallback message when the forecast job has not run. This keeps the single worker responsive: expensive compute is in the worker, the request does one indexed read.

Failure/observability points to mention: the job must be idempotent per day (unique `(sku, forecast_date)`), failures should write a deduplicated `model_monitoring_alerts` row (same pattern as ETL/backup alerts), and the forecast must never block stock movements (separate table). Also state clearly that this is not implemented today: there is no forecast table, no scheduled job, and no Prophet/ARIMA code in the repo; the honest answer lists what exists (facts, job queue skeleton, worker) and what would be added.

---

## 23. Memory management

**L1 · What is a memory leak?**
A memory leak is memory that the program can no longer free because it still holds references to objects that are no longer needed — in a long-running process, usage grows over time until the process crashes or the system slows. In CPython most objects die deterministically when their reference count reaches zero (refcounting); cycles of mutually referencing objects are collected by the cyclic garbage collector (`gc`). Leaks therefore usually come from long-lived containers that keep growing: module-level lists/dicts, caches without bounds, closures that capture large data, event listeners/timers never removed, unclosed cursors/connections, or a thread that never exits.

In JavaScript the same idea applies differently: GC frees objects unreachable from roots (global object, DOM, closures), so leaks look like detached DOM nodes still referenced from arrays, intervals still running after navigation, Chart.js instances holding canvases, or accumulated closures in event handlers. Real-world symptom: the Render instance memory climbs graph-shaped over days and never returns to baseline after idle.

**L2 · Why are bounded caches important?**
A cache that never evicts is a memory leak with a nice name: every distinct key ever requested stays in the dictionary forever. InventoryLogix’s `TTLCache` (`app/utils/cache.py`) bounds memory in two ways: `max_entries` caps the number of entries, and an `OrderedDict` makes eviction LRU — `get()` calls `move_to_end(key)` on a hit, and `set()` runs `while len(self._store) > self.max_entries: self._store.popitem(last=False)` to drop the least recently used entry. Each cache has a tuned cap: e.g. `products_cache` 128 entries, `api_cache` 100, `users_cache` 1000, `dashboard_cache` 32, `landing_cache` 10, `reports_cache` 64.

TTL adds time-based release (`set` stores `time.time() + ttl`, `get` deletes expired entries). Combined with the per-key lock weak-referenced in `_rebuild_locks` (so lock objects for unused keys are garbage-collected), the cache cannot grow without limit even under attack or unique-filter spam. For “why not just a dict”: a plain dict has no expiry and no eviction, so memory would only grow; the bounded cache trades a small chance of recomputation (evicted entry) for a guaranteed ceiling.

**L3 · What happens if you store 100k rows in a module-level list?**
Three problems. (1) **Memory lifetime**: module globals live for the whole Gunicorn process lifetime (one worker, both threads share the process heap), so the 100k-row list is never freed even if it was only needed for one request — memory stays high until restart. (2) **GIL / latency**: building or iterating 100k rows holds the GIL in Python code, blocking the other thread; a request that scans such a list for filtering leaks latency to everyone. (3) **Correctness/consistency**: a shared global list is stale the moment someone writes; all users would read one snapshot with no invalidation, and mutations by one request could race with another. The same applies to a global dict keyed by request/user — cross-request data leak.

The project’s design avoids it: lists are paginated in SQL (`sp_product_list(..., p_limit, p_offset)`, `ProductService.list_products` clamps `per_page` 5–100), aggregates are computed by SQL `GROUP BY`/`SUM`, heavy results go through bounded TTL caches (with invalidation), and exports stream rows (CSV `stream_with_context` route helpers) rather than building one giant string. If a genuinely large dataset must be processed, iterate with a cursor (`for row in cur`) or `fetchmany(n)` and yield the output incrementally, so peak memory is one chunk.

**L4 · Render memory grows over days — list the first five things to check.**
(1) **Cache sizes/stats**: call `stats()` on each named cache (`entries` vs `max_entries`, hits/misses) in a shell or via `/monitoring` — confirm entries are bounded (if a cache somehow grows, find the key producer). (2) **Connection leaks**: `get_pool_stats()`/`_CHECKOUT_TIMES` — if `in_use` is not returning to 0 after requests, a path is not exiting `get_cursor` or holding a global connection; also check `_CONN_BORN`. (3) **Threads/jobs**: the only expected thread is the Gunicorn worker thread(s) plus the optional `app/worker.py` thread (if `JOB_QUEUE_ENABLED`) and an ETL thread; a thread that loops without stopping or grows a local list is a suspect; check the job queue table for accumulating rows and `job_queue` worker logs. (4) **Python objects accumulating**: unbounded module-level structures, logging handlers added per request (each `logging.FileHandler` added on every create_app call — check `create_app` is called once); inspect with `tracemalloc`/`psutil` snapshots over time (`psutil` is a dependency). (5) **Platform side**: Render instance memory graph vs. the app’s own metrics; a GC cycle may show as sawtooth (normal) vs monotonic growth (leak); confirm whether restarts reset it (a restart fixes symptoms). Then fix the cause (bound the structure, close the resource) and set a Gunicorn `max_requests` recycle as a safety net (**Proposed** hardening).

**L5 · Chart.js memory leak cause and fix.**
Chart.js keeps a registry (`Chart.instances`) of every chart created for a canvas/context; creating a new chart on the same canvas without destroying the previous one leaves the old instance, its event listeners and its data arrays alive — repeated re-renders (e.g. on filter change or polling) grow the heap and can cause both duplicate drawing and “canvas already in use” errors. Detached canvases referenced by JS arrays or closures keep their memory even after removal from the DOM.

Fix: keep one chart instance per canvas and reuse it — call `chart.update()` after replacing `chart.data`/`chart.options`; if the structure changes and you must recreate, call `chart.destroy()` first (removes listeners, releases the canvas), then construct the new `Chart(canvas, config)`. Also cancel any `setInterval`/`requestAnimationFrame` tied to the chart on page hide/navigation. In InventoryLogix the charts are currently rendered once per server-rendered page load (no live polling), so the risk is low; the landing hero/screenshot scripts use scoped listeners and respect `prefers-reduced-motion` (no animation loops beyond Three.js’s RAF in `auth-bg.js`, which is a single module-level render loop for the background and stops under reduced motion).

---

## 24. Caching

**L1 · Cache hit vs miss; TTL.**
A cache **hit** means the requested key was found and still valid (not expired) in the cache; a **miss** means it was absent or expired, so the value must be computed/loaded and then stored (if the caller follows the cache-aside pattern). `TTLCache.get` increments `_hits`/`_misses` counters (exposed in `stats()`), so hit ratio = hits / (hits + misses) can be monitored. Example: the first dashboard request after midnight misses `dashboard:YYYY-MM-DD`, runs SQL, stores the context; the next requests hit for up to 300 s.

**TTL** (time-to-live) is the lifetime of an entry: `TTLCache.set` stores `(time.time() + ttl, value)`; `get` compares `time.time() >= expiry` and deletes expired entries (a miss). Each cache instance has its own default TTL (products 300 s, reports 3600 s, api 120 s, monitoring 60 s) and `set` can override per entry (`ttl=` argument). TTL bounds staleness even if an invalidation is missed; invalidation (`cache_bust_*` / `invalidate(prefix)`) makes reads fresh immediately after writes.

**L2 · Which caching pattern is `get_or_set`?**
`get_or_set(key, producer)` implements **cache-aside (read-through)** with a stampede guard: it tries `get(key)`; on a hit returns the value; on a miss it acquires a per-key lock (so only one thread rebuilds the value for that key — the others wait and then re-check the cache inside the lock), calls `producer(substitute)`, `set`s the result with the cache TTL and returns it. The “aside” part is that the cache is not in the data path automatically; the application code explicitly calls `cache.get_or_set(...)` around the load function. It is not write-through (writes go straight to PostgreSQL; caches are invalidated instead) or write-behind (no deferred writes).

Example usage: `suppliers_cache.get_or_set("list_all", SupplierRepository.list_all)` in the `suppliers()` route; `api_cache.get_or_set(make_key(prefix="products", **params), _load)` in the products API; `dashboard_cache.get_or_set(dash_key, _build)`; `eoq_cache.get_or_set("eoq:table", _load)`. The per-key lock (`_rebuild_locks` WeakValueDictionary of `threading.Lock`) prevents the classic cache stampede where N concurrent misses all run the expensive producer; the double-check inside the lock handles the case where another thread populated the key while waiting.

**L3 · List three caches and their TTLs, and what busts them.**
(1) `products_cache` (TTL 300 s, 128 entries) holds product lists/details and the `ai_product_list` used by intelligence pages; busted by `cache_bust_products()` (called from product create/update/delete, movement writes via `cache_bust_movements`, PO writes via `cache_bust_purchase_orders`) — `invalidate("")` clears the whole cache. (2) `dashboard_cache` (TTL 300 s, 32 entries) holds the dashboard context keyed `dashboard:YYYY-MM-DD`; busted by `dashboard_cache.invalidate("dashboard:")` from the same `cache_bust_*` functions. (3) `reports_cache` (TTL 3600 s, 64 entries) holds heavy report queries; cleared with `reports_cache.invalidate("reports:")` (or whole-cache in `cache_bust_products`/movements/PO) — reports read fact tables so they are the most expensive and get the longest TTL.

Other named caches: `suppliers_cache` 300 s; `global_cache` 600 s (`reorder_count`, settings); `api_cache` 120 s (REST GETs, `purchase_orders:board`); `landing_cache` 600 s; `monitoring_cache` 60 s; `eoq_cache` 600 s; `replenishment_dashboard_cache` 300 s; `replenishment_alerts_cache` 180 s; `users_cache` 300 s (login lookup, invalidated by `invalidate_user_cache`). The invalidation strategy is documented as intentionally broad (DB-014): correctness-safe cold reads after writes, because every busted cache is genuinely affected by its write path.

**L4 · A manager edits a product and a viewer still sees old price for 5 minutes — what happened?**
Five minutes is the `products_cache`/`dashboard_cache` TTL (300 s) and the `api_cache` TTL is 120 s — so the timing suggests the product update route did not miss its `cache_bust_*` call, or the viewer is hitting a different cache/key that wasn’t invalidated. Debug path: (1) check the route (`product_create`/`product_edit` in `app/routes/ui.py` or the API `update_product` in `app/routes/api.py`) — it should call `cache_bust_products()` after the write; (2) check `make_key` prefixes used by the API list (`prefix="products"`) match `api_cache.invalidate("product")` which matches both `products:` and `product:<id>`; (3) check whether the viewer’s page reads through a cache the bust doesn’t clear (e.g. `eoq_cache` if the price is used for EOQ total cost, `reports_cache` for reports — `cache_bust_products()` invalidates products, dashboard, reports, global, api product keys, landing, replenishment); (4) verify in a test/shell: set the cache key, perform the update, read the key — it should be `None`; (5) check whether the write went through a path that bypasses the services (a script, direct SQL) and therefore never called the bust.

If the code path is fine, the next suspect is the cache key mismatch (a key with no prefix or an unexpected prefix not matched by `invalidate(prefix)` — the N1 note in `make_key` ensures the colon so `reports:` keys match). The fix is to add the missing bust or correct the prefix; the TTL is only the safety net (staleness bounded at 300 s), not the mechanism. Mention the trade-off: busting is broad, so frequent writes make the cache cold and force DB reads (correctness over cache efficiency).

**L5 · Why is Redis needed only when you add workers?**
With one Gunicorn worker (`--workers 1` in `render.yaml` and `run.py`), there is one Python process and one heap: the in-process `TTLCache` instances are the only cache, every write’s `cache_bust_*` invalidates the same dictionaries every reader uses, and Flask-Limiter’s `memory://` store sees all requests — so per-process state is complete and consistent (the module docstring in `cache.py` says exactly this: “Single-process by design: the deployment is pinned to one gunicorn worker”). The database-backed state (`user_sessions`, `idempotency_keys`, `rate_limit_state`, job queue) is intentionally in PostgreSQL so it survives workers/restarts.

The moment you run multiple workers or instances, each has its own cache and its own limiter counters: a write handled by worker A busts only A’s cache, so worker B serves stale data until its TTL expires (consistency bug), and rate limits multiply by the number of workers (security bug). Redis solves both by making them shared: a shared cache (or at least shared invalidation via pub/sub) and a shared limiter storage (`RATELIMIT_STORAGE_URI=redis://…`) — plus sessions could move to Redis if the cookie approach changed. The login lockout would not need moving (already in PostgreSQL `rate_limit_state`). So the correct viva answer is not “Redis is faster” — it is “Redis is the shared-state requirement when the single-process assumption ends”, and the migration is contained because all caching goes through `app/utils/cache.py`.

---

## 25. Concurrency and race conditions

**L1 · Define race condition.**
A race condition is a bug where the outcome depends on the relative timing or interleaving of concurrent operations. Two requests can both read the same state and make decisions based on the stale view, producing an invalid result (double-spend, oversell, duplicate row, lost update). Classic example in inventory: stock = 1, two workers both read 1, both decide it’s enough, both write 0 → two sales from one unit. Preventing races needs either serialisation (locks/transactions), atomic conditional operations, or idempotency/deduplication.

In a Flask app with multiple threads (Gunicorn 2 threads here) or multiple workers/processes, any read-then-write sequence in Python without a DB lock is a race candidate. The project’s main defence is to push the critical read+tests+write into PostgreSQL procedures with `SELECT … FOR UPDATE` and to use advisory locks/unique constraints for the remaining cases.

**L2 · Lost update example in inventory.**
Lost update: two transactions read the same row, each modifies it based on the value read, and the second commit overwrites the first change. Stock example: stock = 10; request A (OUT 3) reads 10, computes 7, delays; request B (OUT 4) reads 10, computes 6, commits stock = 6; request A resumes and `UPDATE products SET current_stock = 7` → B’s OUT of 4 is lost (6→7 is wrong: should be 3). If the rule stayed in Python read-then-write, that is exactly what happens without locking.

How the project avoids it: `sp_movement_record` locks the product row (`SELECT current_stock … FOR UPDATE`) before computing, so B blocks until A commits; when B resumes it re-reads the *latest committed* value (A’s 7) and applies its own delta (7 − 4 = 3). The delta is applied on current committed stock, not a stale read. For metadata (product name/price) updates there is no lock — two managers editing the same product is last-write-wins (`sp_product_update`), which is acceptable and documented; optimistic locking with a version column would be the fix if needed (**Proposed**).

**L3 · How does the project prevent overselling?**
The guarantee lives in `sp_movement_record` (`app/database/procedures.sql`): it begins `SELECT current_stock INTO v_stock FROM products WHERE id = p_product_id AND deleted_at IS NULL FOR UPDATE;` — the `FOR UPDATE` row lock makes concurrent transactions on the same product serialize. It computes `v_delta` (negative for OUT), checks `IF v_stock + v_delta < 0 THEN RAISE EXCEPTION 'Insufficient stock: have %, need %'` and on success inserts the `movements` row and updates `products.current_stock` in the same transaction (`get_cursor(commit=True)`). If the check fails, the procedure raises and the transaction rolls back — no movement, no stock change.

Application-side, `MovementService.record` performs the same arithmetic first only to produce a friendly `MovementError("Stock-out would create a negative balance.")`, but that pre-check is not relied on for correctness (two requests could both pass it); the procedure’s lock + check is the authority. A `trg_validate_movement` trigger is an extra validation layer. So “can two users sell the last unit?” — no: the second transaction waits (up to `lock_timeout` 5 s), reads stock 0, raises, and rolls back. This is pessimistic locking implemented in the database where it must be; no Python-level lock or in-process mutex is involved (which is also why it still works with multiple threads/workers).

**L4 · Two concurrent supplier creates with case-variant names — result?**
`SupplierRepository.name_exists` checks `LOWER(BTRIM(name)) = LOWER(BTRIM(%s))` among active suppliers and `SupplierService.create_with_products` raises “already exists” if it finds one. Two concurrent requests with `Acme` and `acme` can both run the check before either inserts (READ COMMITTED — neither sees the other’s uncommitted row), both see no match, and then both execute `sp_supplier_create`. The database unique index `uq_suppliers_name_live` is on `name` **exactly** (case-sensitive), so `Acme` and `acme` are distinct values and both inserts succeed → two active suppliers differing only by case. That is the documented residual race gap (the service docstring says the DB index is the backstop for identical-name races, not case variants).

Closing it: add a partial unique expression index `CREATE UNIQUE INDEX uq_suppliers_name_live_ci ON suppliers (LOWER(BTRIM(name))) WHERE deleted_at IS NULL` (and keep/adjust the existing exact one) so the database rejects the second insert with `UniqueViolation` (mapped by `is_unique_violation` to the friendly error, now covering case variants under concurrency). That is DDL across environments, so it is **Proposed**; today the pre-check handles sequential duplicates and the exact index handles same-name races.

**L5 · How would you add optimistic locking to product edits?**
Add a `version INTEGER NOT NULL DEFAULT 1` column to `products` (and optionally `updated_at` as a hint). Every update becomes conditional: `UPDATE products SET name = %s, …, version = version + 1 WHERE id = %s AND version = %s` (via `sp_product_update` returning the rowcount or the new version). The read path returns the version to the form as a hidden input; the update returns `ROW_COUNT`/`RETURNING version` and if zero rows were affected it means another manager updated the product in the meantime → return 409 Conflict with a message “Product was modified by someone else; reload and re-apply” (UI re-renders the form with a warning). That is optimistic because no lock is held during user think time; conflicts are detected at write time and the loser retries rather than being blocked.

When to use it: metadata edits (price, name, supplier) where concurrent users are possible but rare, so blocking locks are overkill; not needed for stock because the movement procedure holds a short pessimistic row lock inside the transaction. Compare trade-offs: pessimistic locking (`FOR UPDATE`) blocks and guarantees order; optimistic locking scales for read-mostly data but needs retry UX. In this codebase the product update currently has no version check — adding it requires the column + procedure + service change + form hidden field + conflict handling + a test (two sequential updates with a stale version → second rejected) — mark as **Proposed**.

## 26. API and HTTP

**L1 · GET vs POST vs PUT vs DELETE.**
HTTP methods carry intent. **GET** retrieves a representation and must be safe/idempotent (no state change) — `/api/products`, `/inventory`, `/reports`. **POST** submits data to be processed, often creating a resource or triggering an action — `POST /api/products`, `POST /api/movements`, `POST /purchase-orders/<id>/receive`; it is neither safe nor idempotent in the HTTP sense, which is why the app adds `@idempotent()` to write routes. **PUT** replaces a resource with the client-supplied representation — `PUT /api/products/<id>`, `PUT /api/settings`; it is idempotent. **DELETE** removes a resource — `DELETE /api/products/<id>` (in this app it performs a soft delete via `sp_product_delete`).

In Flask the method is declared on the route (`@api_bp.route("/products/<int:product_id>", methods=["PUT","DELETE"])` separately or combined) and rules with a different method on the same path map to different view functions. Flask-WTF CSRF applies to all unsafe methods, so every POST/PUT/DELETE from the frontend carries the CSRF token (`X-CSRFToken` header for `fetch`, hidden field for forms). Using GET for writes would be an error: browsers/prefetchers could trigger them and CSRF protection would not apply.

**L2 · Status codes: 401 vs 403 vs 422 vs 409.**
**401 Unauthorized** means authentication is missing or failed — the request has no valid session/credentials; in this app the custom `unauthorized_handler` returns `401 {"success": false, "error": {"code": "UNAUTHORIZED", …}}` for `/api/*` (and a redirect to login for HTML pages). **403 Forbidden** means the user is authenticated but not allowed — e.g. a viewer calling a write route (role check `abort(403)`), or an admin whose `/admin` session expired. **422 Unprocessable Entity** means the request was well-formed (JSON/form parsed) but semantically invalid — validation failures from services return `api_error("VALIDATION_ERROR", message, status=422)` (e.g. missing name, negative price, invalid movement type). If the same SKU exists, `create_product` returns **409** with code `DUPLICATE_SKU` because it is a conflict with existing state rather than malformed input.

Other codes used: 400 Bad Request (CSRF/malformed), 404 Not Found (`PRODUCT_NOT_FOUND`, missing PO), 409 also for `DUPLICATE_REQUEST_IN_PROGRESS` when an idempotency key is currently in flight, 413 File Too Large (body above `MAX_CONTENT_LENGTH` 5 MB), 429 Rate Limited (`RATE_LIMITED` from Flask-Limiter), 500 Server Error. The rule of thumb: 4xx = client's problem, 5xx = server's problem; 401 is "who are you?", 403 is "I know you, but no", 409 is "conflict with current state", 422 is "understood but semantically wrong".

**L3 · Describe your JSON envelope and where it’s produced.**
All REST endpoints use a consistent envelope produced by two helpers in `app/utils/helpers.py`. Success: `api_response(data=None, *, status=200, message=None)` returns `jsonify({"success": 200 <= status < 400, "data": json_safe(data)})` with optional `message`; `json_safe()` recursively converts `Decimal` → `float`, `date`/`datetime` → ISO string, dicts/lists recursively, so psycopg2 values are JSON-serialisable. Error: `api_error(code, message, *, status=400)` returns `{"success": False, "error": {"code": code, "message": message}}` with the HTTP status. Routes do `return api_response(rows)` or `return api_error("VALIDATION_ERROR", str(exc), status=422)`; the OpenAPI schema (`/api/openapi.json`) documents `{success, data, error, message}`.

This consistency matters for clients: `http-client.js` and inline scripts can check `data.success` uniformly; the 401/413/429 handlers for `/api/*` also use `api_error` (`UNAUTHORIZED`, `FILE_TOO_LARGE`, `RATE_LIMITED`). Errors from unexpected exceptions are caught in routes and returned as generic errors (e.g. the products-by-supplier route logs the exception and returns `PRODUCTS_BY_SUPPLIER_ERROR` 500 with “Could not load products.”) rather than leaking stack traces or SQL. `json_safe` is the reason `Decimal` values don’t crash jsonify.

**L4 · Client retries a POST after a timeout — what happens in the API?**
If the client includes an idempotency key (`Idempotency-Key` / `X-Idempotency-Key` headers for the API, or `idempotency_key` in the form), the `@idempotent()` decorator first **reserves** the key: it calls `sp_idempotency_reserve(key, user_id)` which inserts a row if new, relying on the unique index `uq_idempotency_key_user (key, user_id)`; returns True if this caller owns the fresh key, False if it already exists. On a retry while the first request is still executing, `reserve` returns False and `check_idempotency` finds a row with `response_json IS NULL` → the decorator responds `409 DUPLICATE_REQUEST_IN_PROGRESS` (“An identical request is already being processed”). On a retry after the first request completed, `check_idempotency` returns the stored response: JSON responses are replayed with `api_response(cached["data"], status=cached["status"], message=cached["message"])` and header `Idempotency-Replayed: true`; UI form POSTs store the redirect Location (`{"redirect": …}`) and replay it as a redirect with the same header — so the view is not executed a second time and no duplicate row is created. If the first request failed with 4xx/5xx or returned an unrecordable response, the decorator calls `release_idempotency` (deletes the reservation where `response_json IS NULL`) so the client can correct and retry; an unhandled exception also releases the reservation so the key isn’t stuck.

If the client does **not** send an idempotency key (`@idempotent()` without `required=True` simply skips), nothing prevents a duplicate POST at the API layer — but database constraints still guard the dangerous cases: `po_number` unique (duplicate PO create → `POError`/409 path), SKU unique (409 `DUPLICATE_SKU`), supplier name unique; movements have no natural unique constraint (retries could duplicate a movement). `tests/test_idempotency_ui.py` covers double-submit replay: same key → second response has `Idempotency-Replayed: true` and only one row exists.

**L5 · Why does `/api/openapi.json` exist and how is it kept in sync?**
It exists so the REST surface is documented and contract-testable: `app/routes/openapi.py` defines `_PATHS` (a list of (path, {method: summary}) entries plus schemas) and `openapi_bp` serves `GET /api/openapi.json` returning an OpenAPI 3.0 JSON document (`openapi`, `info`, `paths`, `components.schemas.ApiResponse`). It also powers `/api/openapi.json` for reviewers and could generate clients later.

It stays in sync because of a contract test, `tests/test_openapi_contract.py`: it walks Flask’s live `app.url_map` (normalising `<int:id>`/`<sku>` to `{id}`/`{sku}` and collapsing `/v1` prefixes), asserts that **every** `/api` and `/ai` rule (method, path) appears in the spec, and vice versa for the canonical prefixes — drift fails the build. That is why adding the new `GET /api/products/by-supplier/{supplier_id}` endpoint required adding its entry to `openapi.py` and re-running the contract test (4 tests passed). The spec is hand-written but enforced by the test, so the documentation cannot silently rot.

---

## 27. Deployment

**L1 · Why not use Flask’s dev server in production?**
Flask’s `app.run()` uses Werkzeug’s development server: it is single-process (no real concurrency), single-threaded by default, not tuned for production workloads, and its debug mode exposes the interactive debugger (arbitrary code execution on exceptions — never expose it) and the auto-reloader (restarts on file changes). It also lacks production features like proper access/error logging, worker supervision, timeouts and graceful restarts. `DevelopmentConfig` keeps `DEBUG = True` for local development (and `run.py` opens the browser there).

In production (`FLASK_ENV=production` or Render’s `RENDER_INSTANCE_ID`), `run.py` does not call `app.run(debug=True)`; it calls `_serve_with_gunicorn`, which runs the already-created `app` through Gunicorn with `bind`, `workers: 1`, `threads: 2`, `timeout: 120`, `accesslog: "-"`, `errorlog: "-"`; and `render.yaml` uses the equivalent command `gunicorn run:app --workers 1 --threads 2 --timeout 120 --access-logfile -`. Gunicorn is a production WSGI server: it supervises worker processes, restarts dead ones, enforces timeouts and logs.

**L2 · What is Gunicorn’s role?**
Gunicorn (“Green Unicorn”) is a pre-fork WSGI HTTP server for Python: a master process binds the port, forks worker processes that each load the Flask app, and forwards incoming requests to them; the master supervises workers (restart on crash, worker timeout kill), handles signals for graceful restarts, and writes access/error logs. It speaks HTTP to clients and the WSGI interface (`app(environ, start_response)`) to Flask — the WSGI boundary means Flask doesn’t handle sockets itself.

In this project Gunicorn’s configuration is deliberately small: **one worker** so the in-process TTL caches (`app/utils/cache.py`) and Flask-Limiter `memory://` store are coherent, and **two threads** so one worker can handle a second request while the first waits on the database (psycopg2 releases the GIL during I/O). `--timeout 120` kills a worker stuck in a request for two minutes (our `statement_timeout` 60 s usually fires first), and `--access-logfile -` sends request logs to stdout so Render captures them. Gunicorn does not run on Windows, which is why `run.py` falls back to the built-in server when the import fails.

**L3 · Show the Render start command and explain each flag.**
From `render.yaml` (and mirrored in `run.py`): `gunicorn run:app --workers 1 --threads 2 --timeout 120 --access-logfile -`.

- `run:app` — the WSGI entry: module `run`, object `app` created in `run.py` via `create_app(_default_env())`.
- `--workers 1` — one worker process: single Python heap so the twelve in-process caches and the `memory://` limiter are exact; also keeps the database connection pool at 20 (one pool per worker). Scaling horizontally would need shared cache/limiter (see caching answers).
- `--threads 2` — two request-handling threads per worker (sync worker with gthread threads): modest concurrency covering DB waits without oversubscribing a free-tier instance.
- `--timeout 120` — Gunicorn kills a worker whose request exceeds 120 s (backstop; `statement_timeout=60000` and `lock_timeout=5000` in `connection.py` usually bound a query first).
- `--access-logfile -` — access log to stdout so Render’s log viewer captures it; error logs default to stdout/stderr too.

The rest of the blueprint: `buildCommand: pip install -r requirements.txt`, `healthCheckPath: /api/health`, `autoDeploy: true`, env vars `FLASK_ENV=production`, `DATABASE_URL` from the Render Postgres database, generated `SECRET_KEY`, `RESEND_API_KEY` (sync: false, set manually), `MAIL_FROM=onboarding@resend.dev`, `MAIL_USE_TLS=true`, `PASSWORD_RESET_TTL_MINUTES=5`.

**L4 · Moved to a bigger machine, still slow on reports — why might the single worker still bottleneck?**
Vertical scaling gives more CPU/RAM to the instance, but the app still runs **one Gunicorn worker process** with two threads, and Python has the GIL: only one thread executes Python bytecode at a time, so a CPU-heavy Python computation (the dashboard’s `ai_savings` loop over EOQ rows, or JSON serialisation of a large payload) blocks the other thread. Reports are SQL-heavy too: they hit the single PostgreSQL primary (often the free tier shares CPU/IO), and `reports_cache` only helps after the first cold request per filter combination (TTL 3600 s) — a large or new filter set still runs the SQL, and `statement_timeout` 60 s caps runaway queries but not slow ones.

So a bigger box doesn’t fix: single-process execution (add workers/instances, which needs Redis for cache/limiter coherence), the single database’s CPU/IO (read replica for reports), or missing indexes/aggregation (use the fact tables and `EXPLAIN ANALYZE`). The diagnosis order: check slow-request logs (`SLOW: GET /reports - X s`), inspect the query plan, check `reports_cache` hit/miss stats, then scale. Also note that Render free tier may sleep; cold start looks like slowness.

**L5 · Rollback scenario: new deploy breaks DB queries — step-by-step recovery.**
Step 1: confirm the deploy is the cause — check Render deploy history/time vs error start; look at the runtime logs for the first error (`ERROR`/`LOGGER.exception` tracebacks, `QueryCanceled`, missing column/relation errors). Step 2: **roll back the web service** to the previous deploy from Render’s deploy history (or revert the commit and let `autoDeploy` rebuild) — this restores the previous application code within a minute or two. Step 3: if the new deploy also changed the schema (SQL files applied at boot by `init_schema()`/`_apply_sql_files`), the old code may be incompatible: remember schema changes here are mostly additive (`CREATE TABLE IF NOT EXISTS`, `ADD COLUMN IF NOT EXISTS`), so old code usually tolerates newer columns; if a column was dropped/renamed, restore from the latest encrypted backup using `backup_service.py` (admin restore route, advisory-locked) — this is why backups are taken. Step 4: reproduce the failure locally against the test DB (`create_app("testing")`, run the failing route/test), fix the code/SQL in a branch with a regression test. Step 5: redeploy and verify `/api/health` plus the failing page. Prevention to mention: run tests before pushing (no CI gate currently — **Proposed**), add migrations through Flask-Migrate for schema changes instead of blind SQL application, and deploy during low traffic.

---

## 28. Gunicorn and Render

**L1 · What is a worker?**
A Gunicorn worker is a child OS process forked by the Gunicorn master; each worker loads the WSGI application (`run:app`) into its own Python interpreter, has its own memory (module globals, in-process caches, connection pool, thread pool) and accepts requests from the master’s shared listening socket. If a worker crashes, the master notices and starts a replacement; if a worker exceeds `--timeout`, the master kills and replaces it. Multiple workers give process-level parallelism (bypassing the GIL) but separate state: here there is **1 worker** (`--workers 1`), so all requests in a deployment go through one process and its 2 threads.

**L2 · Worker timeout — what happens when it expires?**
Gunicorn tracks how long a worker takes to handle a request (the master sends a heartbeat via the worker’s temp file/pipe; if no response within `--timeout`, default 30 s, here 120 s, the master judges the worker hung). It sends SIGABRT/SIGKILL to the worker and starts a fresh worker; the hung request’s client connection is dropped (502/504 from the proxy or connection reset) and any in-flight transaction on that worker’s connections is aborted/rolled back by PostgreSQL when the socket closes. Because the timeout only bounds the HTTP request, long operations should not run inside a request — that is why ETL can run in a background thread or job queue, and why DB-level `statement_timeout` 60 s cancels slow queries before the Gunicorn timeout.

For our app: a request blocked on a DB lock is killed by `lock_timeout` 5 s (`LockNotAvailable`), a long query by `statement_timeout` 60 s (`QueryCanceled`), and a genuinely hung Python call by Gunicorn at 120 s. The master restarts the worker — losing its in-process caches (cold re-read from DB — safe).

**L3 · Health check endpoint?**
`GET /api/health` is registered in `app/routes/api.py`; it reports liveness plus database connectivity — it executes a lightweight DB check (SELECT 1 style or `sp`-free query) inside a try/except, returning JSON `{success: true, data: {status: "ok", database: "ok", …}}` with 200 when healthy, and logs a warning + returns an error status when the DB check fails. Render’s `render.yaml` sets `healthCheckPath: /api/health`, so the platform polls it to know the service is up (and to route/restart); it is cheap and does not depend on cached data. Note: the handler runs on every poll, so it must not be heavy or rate-limited away; the default limiter (200/min) is well above a 30-second poll rate.

**L4 · Cold start behaviour on free tier — what does the user observe?**
On Render’s free plan, a web service is spun down after a period of inactivity and started again on the next request. For a real user the first request after idle takes several seconds (queueing the wake-up plus the app’s `create_app` bootstrap), while subsequent requests are fast. `create_app` runs `bootstrap_database()` at startup, which first does `_schema_exists()` (one `SELECT` on `information_schema` to see if `products` exists) — if the schema exists it skips applying SQL files (fast path, saving ~60–120 s on a remote DB) and only re-applies repair SQL if `RUN_REPAIR_SQL_ON_STARTUP` is true; connections are then opened lazily on the first request (`get_connection`), and the first DB call on a freshly woken database may be slower (DB wake + TLS handshake). The user may see a spinner / delayed first response, not an error; the health check may show a cold-start delay during start. Also: free-tier Render spins down — a background thread (e.g. ETL) would be killed with the instance; the job queue guarantees jobs survive restarts because they’re rows in `job_queue` and requeued if stale.

**L5 · Why is `--preload` not used / what would it change?**
`--preload` tells Gunicorn to load the application (`run:app`, including `create_app`) in the master **before forking** workers, so workers share the imported code (copy-on-write memory) and expensive import-time setup runs once. With the default (no preload), each worker imports the app independently after fork. Here there is only one worker, so preload gives no memory advantage; worse, `create_app` performs `bootstrap_database()` (which connects to the DB, applies repair SQL, maybe seeds/ETL depending on flags) and starts the job-queue worker thread when `JOB_QUEUE_ENABLED` — running that in the master would mean database side effects happen in the master process, and the forked workers would inherit a possibly open connection/pool and a thread (forking with threads is risky: locks can be held by threads that don’t exist in the child). So no preload keeps the startup side effects in the worker process and keeps forking clean. If you ever did use preload, you would move bootstrap out of import time into an explicit startup hook. Also note `run.py`’s `_serve_with_gunicorn` constructs the app first and passes it to a custom `BaseApplication` — a different path than the CLI `gunicorn run:app`; both end up single-worker.

---

## 29. Testing

**L1 · Unit vs integration test.**
A **unit test** exercises a small piece of code in isolation — no network, no real database — e.g. `calculate_eoq(1000, 500, 10) ≈ 316.2278`, `validate_sku("ab-1")`, `validate_positive_number("abc")` raising `ValidationError`, or `calculate_replenishment_qty` with a dict product (deficit arithmetic). A failure pinpoints the function. An **integration test** wires real pieces together — Flask test client → route → service → repository → PostgreSQL test database — e.g. `auth_client.post("/suppliers", data={...})` creates supplier + product and returns 302, or `test_candidate_total_matches_rows` runs `ProductRepository.get_reorder_candidates` against the test DB. It catches wiring/transaction/query problems that unit tests miss.

The project has both: helper/validator/service tests in `tests/test_services.py`, `tests/test_security.py`; route/DB tests in `tests/test_form_endpoints.py`, `tests/test_e2e_flows.py`, `tests/test_roles.py`, `tests/test_api.py`; plus contract tests (`test_openapi_contract.py`), frontend/CSP tests (`test_frontend_mitigations.py`) and failure-injection regression tests (`test_issue03_regressions.py`). The suite collects 842 tests (834 passed, 7 pre-existing failures, 1 skipped at last run).

**L2 · What fixture gives you a clean DB?**
`tests/conftest.py` defines the fixtures: `app` calls `create_app("testing")` (so `TestingConfig` is used: `TESTING=True`, `WTF_CSRF_ENABLED=False`, `DB_NAME` default `inventory_db_test`, `JOB_QUEUE_ENABLED=False`), and the client fixture returns `app.test_client()`. Crucially, `conftest.py` guards the database: it refuses any DB name that doesn’t end with `_test` (so an accidental production DB is never wiped) and clears `DATABASE_URL` and libpq host overrides (`PGHOST` etc.) so the test settings can’t be silently redirected by environment variables. The test database `inventory_db_test` is created once locally (`createdb -U postgres inventory_db_test`), and individual tests clean up only rows they created (e.g. a `_cleanup` autouse fixture deleting by a unique `RUN` tag) so tests are independent.

Authentication in tests avoids the login rate limiter: `_session_client(app, username)` in `tests/test_frontend_mitigations.py` logs a user in by injecting Flask-Login session keys (`_user_id`, `_fresh`, `_id` captured from `_create_identifier`) directly into the test client’s session — so 800+ tests don’t exhaust the 5/min login limit. Tests that test the login flow itself use a fresh client and accept the limiter.

**L3 · Show three tests you wrote and what each proves.**
First, `tests/test_form_endpoints.py::test_supplier_create_invalid_product_creates_nothing`: POST a supplier with a duplicate SKU as the second product row; asserts the response redirects, the supplier row count is 0 and the product SKU count is still 1 — proving atomic rollback across supplier + products (the `get_cursor(commit=True)` transaction and the route’s validate-before-write). Second, `tests/test_form_endpoints.py::test_purchase_order_rejects_product_from_another_supplier`: create two suppliers each with a product, then POST a PO with supplier B and supplier A’s product; asserts the flash “does not belong to the selected supplier” and zero PO rows — proving the server-side supplier↔product invariant that the dropdown enforces only in the UI.

Third, `tests/test_frontend_mitigations.py::test_asset_versions_match_content_hash`: scans every template for `url_for('static', filename='...css|js')?v=…` references and asserts the `?v=` equals `md5(file bytes)[:8]` (the test embeds RED evidence by showing a mutated hash fails), and asserts `asset_hash` uses the same algorithm — proving cache-busting discipline so browsers never serve stale CSS/JS. Other high-value examples: `test_roles.py` viewer 403s on write POSTs; `test_issue03_regressions.py::test_f4_failed_rollback_does_not_mask_original_stage_error` injects a failing ETL stage and asserts the original `ValueError` surfaces (not the rollback error); `test_api.py` tests for `/api/products/by-supplier` (auth required, only that supplier’s products returned).

**L4 · A test passes locally and fails in CI — list causes.**
(1) **Environment/config**: different Python version, missing env vars, a different database name/host — tests here must target a `_test` database; a CI that sets `DATABASE_URL` could override conftest unless conftest clears it. (2) **Test order/state**: tests that assume an empty table or rely on another test having created data; shared database state left from a previous run; Flask-Limiter memory buckets exhausted by earlier tests (the rate-limit tests are known to fail if run after other login attempts — the suite has 4 pre-existing failures there). (3) **Time/timezone**: code using `datetime.utcnow()` vs aware `datetime.now(timezone.utc)`; tests using freezegun or date-boundary logic (dashboard key `dashboard:YYYY-MM-DD`, "today" queries) can flip at midnight UTC. (4) **External services/network**: Google Fonts/Resend/SMTP not available in CI (tests should not call them; e.g. password reset email failure path is mocked/captured). (5) **Filesystem/working directory**: relative paths like `inventorylogix.log` or SQL paths resolved from CWD. (6) **Concurrency/polling**: background threads (job-queue worker, ETL) start differently under testing flags. Diagnosis: run the exact failing test alone, then the file, then the suite; compare env; add fixtures that reset limiter state or DB rows.

**L5 · How do you prove a cache invalidation works?**
Write a test against the cache API directly plus a route test. Direct: set a value with `products_cache.set("products:list", snaphot)` (or call `get_or_set` with a producer), call the mutation helper (or `ProductService.create` with a test DB row), then assert `products_cache.get("products:list") is None` — i.e. the `cache_bust_products()` in the write path invalidated the prefix. Also assert the boundary: `cache_bust_movements()` does **not** invalidate `landing_cache` or `suppliers_cache` (the code comments say “DON’T bust”), so tests should pin both what is cleared and what is preserved. `tests/test_cache.py` contains this kind of coverage (hit/miss, TTL expiry, prefix invalidation, per-key lock). Route-level: create a product via `POST /api/products` with a `products_cache` entry pre-seeded, then GET the list and assert the new product is present (the route repopulates the cache after invalidation). The RED evidence style used throughout the test suite (crafting a mutated/failing sample first) is good practice to show that the test can actually fail.

## 30. Debugging

**L1 · Syntax vs runtime vs logical error.**
A **syntax error** breaks parsing before execution — Python `SyntaxError`/`IndentationError`, JavaScript `SyntaxError` in console; the code never runs, and the error names a line. A **runtime error** (exception) occurs while executing valid syntax — `ZeroDivisionError` in EOQ with H=0 (`calculate_eoq` guards against it), `TypeError`/`AttributeError` on `None`, `psycopg2.errors.UniqueViolation` from a duplicate SKU, `OperationalError` if the DB is down; these raise and show a traceback, and become 500s or caught domain errors in the app. A **logical error** is a program that runs but computes the wrong result — e.g. wrong deficit formula, wrong `ENVIRONMENT` used, `current_stock` updated by the wrong delta; no exception occurs, so testing and reading the logic is your only detection.

In InventoryLogix you can point to fixes for each kind: a `math.nan` passing `number < 0` was a logical error in validation (fixed with `math.isfinite` in `validate_positive_number`); an empty `float("abc")` raised `ValueError` as an unhandled runtime error (now caught); a missing `if H <= 0` guard would be a runtime `ZeroDivisionError` (guarded in `calculate_eoq`).

**L2 · Read a traceback — which line first?**
Read a Python traceback **from the bottom up**: the last line gives the exception type and message (`ValueError: stock …`, `psycopg2.errors.UniqueViolation: duplicate key value violates unique constraint …`, `KeyError: 'sp_product_create'`), then walk upward through the stack, skipping library internals, until you reach the deepest frame in the project’s own code — that is usually where the fix belongs (the caller line tells you what input caused it). The frames above show the request path (`route → service → repository → get_cursor`), which tells you which layer caught or leaked it. Flask adds its own frames around the view; Jinja errors name the template file and line.

Example: a `UniqueViolation` traceback ends in `cur.execute("SELECT sp_supplier_create(...)")` in `supplier_repo.py`, called from `SupplierRepository.create_with_products`, called from `SupplierService.create_with_products`, called from `suppliers_create` in `ui.py`. Bottom line: duplicate supplier name (constraint `uq_suppliers_name_live`). Reading upward shows the unique violation happened on supplier insert (first statement) not product. Fix: the service’s `name_exists` pre-check or `is_unique_violation` mapping. In the browser console, JavaScript errors show the file:line and stack similarly.

**L3 · A page returns 500 only for a manager, not a viewer — where do you look first?**
Role-specific code path. A viewer doesn’t execute the write paths, so the difference is likely in code reachable only by manager/admin: a write route with `@write_roles_required`, code depending on `current_user.role` (permissions, admin middleware `_enforce_admin_session_timeout` for `/admin/*`), or data the viewer never loads (e.g. an edit form that renders `suppliers`/`warehouses` dropdowns). First: look at the server log for the `LOGGER.exception("Server error: %s", err)` traceback (it includes the stack — the frame tells you the view/line); check the exact URL and method the manager hit (DevTools Network tab) and reproduce with a manager test client (`_session_client(app, "manager")` or the demo manager/Manager@123 login).

Then inspect the differences: does the route read `request.form`/`g.user_id`; does it call a service that raises; does the template access a variable only passed for certain roles; is it an admin URL being hit with a manager session (the role decorator should abort 403, not 500 — if 500, maybe the decorator is missing/wrongly ordered or the middleware hit an unexpected type, e.g. `admin_last_activity` parse). Write a regression test with a manager session that reproduces the 500 and asserts the fix (role-aware template data or proper flash/403). The task’s roles tests and `test_admin_session_middleware.py`/`test_admin_self_protection.py` are the reference patterns.

**L4 · Data saves but the list doesn’t show it — checklist.**
(1) **Cache**: the list endpoint is cached (products_cache/api_cache TTLs 300/120 s); did the write call the matching `cache_bust_*` (product create → `cache_bust_products()`; movement → `cache_bust_movements()`; PO → `cache_bust_purchase_orders()`; supplier → `cache_bust_suppliers()`)? Check whether the key prefix (e.g. `products:`) matches the invalidate prefix. (2) **Soft-delete filters**: list SQL uses `WHERE deleted_at IS NULL` (`sp_product_list`, `sp_product_find`, `sp_supplier_list_all`); if the write set `deleted_at` or the row is old/soft-deleted, it won’t show. (3) **Filters/query params**: page default filters (search/category/warehouse/status) or pagination (row beyond page size / not first page) hide new rows; check total count and `page`/`per_page`. (4) **Transaction commit**: the repository used `get_cursor(commit=True)`? A route that used `get_cursor()` without commit would return success and then rollback/close. (5) **Environment**: wrote to one DB (local) and viewing another (test/Render) — `DATABASE_URL`/config. (6) **Jinja variable**: the template loops `products` but the route passed a different name, or the loop is inside a conditional. Verify each with: query the DB directly (`psql`/`get_cursor`), check cache keys in a test, log route inputs.

**L5 · Production-only bug that you cannot reproduce locally — method?**
Start from evidence, not guesses. (1) **Logs**: Render runtime logs (stdout access log + exceptions from `LOGGER.exception`), plus `inventorylogix.log` if served (file handler writes there); find the exact request path/method/time/user and the traceback. (2) **Request data**: reproduce the exact payload (headers, cookies, form values) with the same role against a copy of production data — differences often come from data shape (a NULL column, a soft-deleted row, a product with no supplier, a Unicode name), which local demo data lacks. (3) **Environment diff**: check env vars on Render vs local (`FLASK_ENV=production` disables debug, `TRUSTED_HOSTS`, `TRUST_PROXY`, DB is remote with latency, `SESSION_COOKIE_SECURE=true` requires HTTPS, `DATABASE_URL` uses pooler). (4) **Timing/concurrency**: cold-start, timeouts (`statement_timeout`, Gunicorn 120 s), row-lock contention — reproduce with two sessions or slow query simulation. (5) **Conditional paths**: `if app.config.get("DEBUG")`, `_ensure_database_configured`, rate limiter counters, admin session timeout. (6) Use the `/monitoring` page and `/api/health`; check `model_monitoring_alerts`. Once hypothesised, add a regression test using the production-like data/flag; fix and verify with logs after deploy. If truly not reproducible, add targeted logging (redacted) and observe, don’t blind-fix.

---

## 31. Performance and scalability

**L1 · What is latency vs throughput?**
**Latency** is how long one request takes from the user’s point of view (time to first byte, total response time) — e.g. a dashboard request after cache expiry takes ~1 s (the `SLOW` log threshold in `_log_slow` is 1 s); a cache hit takes milliseconds. **Throughput** is how many requests the system completes per unit time (requests per second) — determined by concurrency × (1 / latency), plus capacity (workers, DB connections). Improving one can hurt the other: batching many requests to increase throughput may raise individual latency; lowering latency (caching) raises throughput. In this app, with 1 worker/2 threads and a pool of 20 connections, throughput is bounded by how long each DB-bound request holds a thread and a connection.

In an inventory system the acceptable latency differs by path: recording a movement must be fast and synchronous (it’s a transaction); the dashboard can be slower (cached 300 s); reports can be much slower (cached 3600 s, fact tables). The design reflects that: caches for read-heavy analytics, short transactions for writes. To measure you would use load tests and log timings — none has been run for this project, so quote design limits, not numbers.

**L2 · Two ways to speed up the dashboard.**
(1) **Cache**: the dashboard context is built once and cached under `dashboard_cache` key `dashboard:YYYY-MM-DD` for 300 s, so after the first request the builder (`_build()` with all its SQL aggregates and Python loops) doesn’t run; hits are dictionary lookups. The reports equivalents are cached for 3600 s (`reports_cache`), monitoring 60 s, and EOQ table 600 s. (2) **Better SQL / pre-aggregation**: the heavy reports already read the star-schema facts (`fact_movement_daily`, `fact_inventory_daily`) instead of scanning `movements` every time (ETL maintains them); for the dashboard you can keep aggregates in SQL with proper indexes (`optimizations.sql` has indexes on movements created_at, product, type; report fact joins use sku) and avoid fetching thousands of rows into Python; `EXPLAIN ANALYZE` guides index additions. Beyond that, cache-bust discipline (not over-invalidating) and moving heavy Python (like `ai_savings` over all products) into SQL or a cached job are options.

**L3 · Which queries would you `EXPLAIN ANALYZE` first?**
Start with the slowest/least-indexed, measured from the `SLOW` logs and the code: (a) the dashboard’s aggregate SQL — `COUNT(*) FILTER`, `SUM(current_stock*unit_price)`, units today, the 30-day average subquery, previous-month delta subquery, ABC ranking by value and slow movers (subqueries with window functions/max) — over `products` and `movements`; (b) the reorder candidates query (`reorder_point > stock + on_order` plus filters) since it is used on alerts and replenishment pages (indexes exist in `replenishment_indexes.sql`/`optimizations.sql`); (c) the report queries joining `fact_movement_daily` to `dim_product` on `sku` with warehouse/category/date filters (the join key is `sku`, not an indexed FK on dim — worth checking it’s indexed); (d) movement list queries with filters/sort (`sp_movement_list`) on a 20k+ table. `EXPLAIN ANALYZE` reveals Seq Scan vs Index Scan, row estimates vs actual, join methods and time per node; fix with indexes (partial where `deleted_at IS NULL`), query rewrite (compute once, filter early), or caching. `statement_timeout` 60 s shows which queries get cancelled.

**L4 · Reports slow after DB grows 10× — plan.**
Diagnose first: `EXPLAIN ANALYZE` the slow report SQL, check whether the plan changed (sequential scan on a large `fact_movement_daily`, sort spill), check cache hit ratio and how many distinct filter combinations exist (`reports_cache` 64 entries). Short/medium-term: add or adjust indexes (composite on fact `(product_id/ sku, date)` and dimension lookups — `optimizations.sql` already has some), pre-aggregate further (monthly rollups table per product/warehouse), narrow the date range defaults, keep caching (3600 s) and consider keyset pagination for detail lists; ensure ETL incremental (it is stage-wise with watermark) doesn’t rebuild the whole warehouse. Long-term (**Proposed**): partitioned fact tables by month (PostgreSQL declarative partitioning), materialised views refreshed by the ETL job, a read replica for reporting traffic so reports don’t compete with transactions, and eventually an OLAP store. Mention measurement: before/after `EXPLAIN ANALYZE` timings and cache hit ratio; verify the reports still match SQL.

**L5 · Design for 100× traffic without rewriting.**
The layered structure makes the scaling path a configuration/infrastructure change rather than a rewrite. Step 1: externalise shared state — implement the existing `app/utils/cache.py` interface over Redis (cache + invalidation pub/sub) and set `RATELIMIT_STORAGE_URI=redis://…`; the callers (`get_or_set`, `cache_bust_*`) stay identical. Step 2: scale Gunicorn — `--workers N` (CPU-bound Python gets real parallelism), more threads or gthread/gevent; size each worker’s pool (`DB_POOL_SIZE`) against the database connection limit, or add PgBouncer in front. Step 3: multiple instances behind a load balancer on Render; sessions are already stateless-ish (signed cookie + `user_sessions` in DB), so any instance can serve any request; sticky sessions not needed. Step 4: database — read replica for reports/analytics (route report queries to a replica connection), keep the primary for writes; partition hot tables (movements/facts) by time; tune autovacuum. Step 5: move heavy/background work to workers — ETL and exports use the `job_queue` (`FOR UPDATE SKIP LOCKED` claiming already implemented), so web workers stay responsive. Step 6: observability (metrics, tracing, alerting) and a load test to measure; fix bottlenecks iteratively. What doesn’t scale unchanged: in-process cache coherence assumptions, single-worker request-bound ETL thread, `memory://` limiter — all listed. The point to stress: the contracts (routes → services → repositories → procedures) don’t change; only the deployment/state layers do.

---

## 32. Future improvements

**L1 · One feature you would add first and why.**
Scheduled reorder notifications: at present the alerts are computed on page read and draft POs are created manually; a scheduled job (the `job_queue` + `app/worker.py` infrastructure already exists, `JOB_QUEUE_ENABLED`) that evaluates `get_reorder_candidates` daily and writes notifications (`notifications` table / `alert_notifier.py` channels) or draft POs would complete the loop from detection to action without a manager having to open the page every day. Why first: it uses existing pieces (candidates, job queue, notification service), directly addresses the project’s core use-case (don’t miss a stockout), and can be implemented without schema redesign. Alternatives worth mentioning: forecasting (bigger, needs data/evaluation), multi-location stock (larger schema change), or 2FA (security). Say what you chose and why.

**L2 · Forecasting vs anomaly detection — difference.**
**Forecasting** predicts future values of a series: given daily/monthly demand history, estimate next period’s demand (and uncertainty). It answers “how much will we sell next month?” and feeds EOQ/reorder decisions (higher forecast demand → higher EOQ and reorder point). Typical tools: ARIMA (autoregressive integrated moving average — linear time series with trend/AR/MA terms), Prophet (additive model of trend + seasonality + holidays, robust to missing data/outliers), exponential smoothing/moving average baselines. **Anomaly detection** flags observations that are unusual relative to expected behaviour — it answers “is this movement abnormal?” (e.g. a stock OUT of 5000 when the product usually sells 20/day), useful for fraud/error detection. Typical tools: Isolation Forest (tree-based outlier scores), Z-score (|x−μ|/σ threshold), SPC control charts (mean ± 3σ with run rules). Forecasting looks forward; anomaly detection looks at the present/past for outliers; both consume the same time-series facts but produce different outputs (forecast values vs anomaly flags) and use different evaluation (MAE/RMSE/MAPE vs precision/recall/labels).

**L3 · How would forecasting integrate with your EOQ/reorder?**
`calculate_eoq` takes `demand_rate` (`products.demand_rate`, annual). With a forecast service, the flow would be: a scheduled job reads `fact_movement_daily` (per product/warehouse daily OUT sums), fits a model (moving average/Prophet/ARIMA), and writes `demand_forecast(sku, period, qty, model, error)`; the EOQ and replenishment calculations would read the forecast-to-date as D (annualised) instead of the static `demand_rate` column, or keep `demand_rate` as a manual override and use the forecast when fresh; reorder point could become dynamic: `forecast_avg_daily_demand * supplier_lead_days + safety_stock` using `calculate_reorder_point` helper. Caching: forecast values should be cached (a `forecast_cache` or reuse `eoq_cache` keys) and recomputed by the job, not per request. Fallbacks: if forecast is missing/stale or the product has too little history, fall back to the static `demand_rate` (current behaviour) so EOQ never becomes `None` accidentally. Evaluation loop: compare forecast vs actual monthly and log MAE/RMSE/MAPE per SKU/product family; only adopt the forecast when it beats the naive baseline. All of this is **Proposed** — no forecasting code exists today.

**L4 · What data would you need for ML forecasting and do you have it?**
You need a long, clean, regularly sampled history per SKU: daily (or weekly) demand/outflow, timestamps, returns/cancellations treatment, promotions/holidays calendars, stockout flags (censored demand — sales are zero because you were out of stock, not because nobody wanted it), and ideally price and lead-time data. Minimum for seasonal models: 2–3 complete seasonal cycles (for monthly seasonality ~24–36 months; weekly patterns need 1–2 years of daily data). Outliers/large one-off orders should be handled or excluded. InventoryLogix’s `fact_movement_daily` (product, warehouse, date, in/out quantities) built by ETL from `movements` provides the raw series; the rebuilt dataset here spans 2024-01-01 → 2026-12-19 (~3 years) with continuous daily movements per the data build — which is enough for simple trend/seasonal baselines and to demonstrate evaluation; but real-world product-level series for a small catalogue (64 active products in the rebuilt DB) is thin for complex deep models. Also demand should be derived from OUT movements excluding adjustments/returns-of-errors and stockout days. Honest answer: we have the granularity and ~3 years of daily facts; we lack consensus data like promotions/holidays and stockout-censoring flags, so start with simple models and add flags first.

**L5 · How would you validate a forecasting model in this project?**
Use time-based (rolling-origin) backtesting, never random shuffle splits on a time series: train on data up to time T, forecast the next horizon (e.g. 7 or 30 days), compare with actuals, then advance T (expanding or sliding window) and repeat; summarise error across windows and per SKU/warehouse. Metrics: **MAE** (mean absolute error, units), **RMSE** (root mean squared error, penalises large misses), **MAPE** (mean absolute percentage error — undefined/explosive when actuals are 0 or near 0, common in intermittent inventory demand, so use MASE or sMAPE/MAE-based instead where zeros occur); also bias (mean error) and service-level outcome (did reorder suggestions prevent stockouts?). Always compare to a **naive baseline** (last period / moving average / seasonal naive) — a forecast that doesn’t beat naive isn’t a win. For intermittent demand, evaluate classification of “demand occurs” and quantity separately. Guard against leakage: use only information available at T (including PO lead times if forecasting reorder). In InventoryLogix you would implement a backtest script reading `fact_movement_daily`, split by date (e.g. train 2024–2025, test 2026 rolling), log metrics per product, and only ship the model when it beats the baseline; also check the effect on EOQ (forecast D change → order quantity/total cost) and that the live fallback to `demand_rate` works. Mention no such evaluation exists today (no model code); this is the proposed methodology.

---

## 33. Project defence

**L1 · What was your contribution/ownership?**
This is an individual MCA project: I designed and built the application end to end — database schema (`app/database/schema.sql`, `procedures.sql` with 78 stored procedures, `triggers.sql`, `warehouse.sql`), ETL pipeline (`etl.py`), Flask application factory and 14 blueprints, services and repositories, authentication/RBAC/CSRF/rate limiting/security headers, Jinja templates and JavaScript, cache layer, idempotency, job queue, backup service, test suite (842 collected tests), and the Render deployment blueprint. I also used open-source libraries (Flask ecosystem, Chart.js, Plotly, Three.js, GSAP) and vendor assets, and I integrated/configured them rather than writing them. Owning the whole stack means I can explain any layer an examiner points to.

**L2 · Which part are you least confident about and how would you fix it?**
Pick a real, honest gap and pair it with a concrete plan. Good candidates: (a) **scaling assumptions** — the in-process cache and `memory://` limiter are correct only for one Gunicorn worker; the fix is moving the `app/utils/cache.py` interface to Redis and the limiter storage to Redis, then adding workers; (b) **forecasting/anomaly** — not implemented; the fix starts from `fact_movement_daily` with a backtested baseline (MAE/RMSE vs naive) before anything else; (c) **case-insensitive supplier uniqueness race** — the app pre-check is case-insensitive but the DB index is exact-name; fix with a partial unique index on `LOWER(BTRIM(name))` and map the violation; (d) **optimistic locking** absent on product metadata edits — add a `version` column and conditional update; (e) **7 pre-existing failing tests** — the 4 rate-limit expectation tests expect 10 attempts while the code is 5/min and 3 job-queue ETL tests; fix the tests/code mismatch rather than ignoring them. Saying which one and exactly how you would fix it shows self-awareness without pretending it is already done.

**L3 · Show one bug you found and fixed with evidence.**
Several real ones from the codebase work: (1) **Idempotency check-then-act race** — two concurrent retries could both pass `check_idempotency` before either recorded a response; fixed by reserving the key first with `sp_idempotency_reserve` (unique `(key, user_id)` index) in one transaction, replaying only after commit, and releasing reservations on failure; evidence is the comments “L2 TOCTOU fix” in `app/utils/idempotency.py` and idempotency tests. (2) **Cache stampede** — concurrent misses rebuilt the same key; fixed with a per-key `threading.Lock` in `TTLCache.get_or_set` (double-check inside lock). (3) **NaN validation gap** — `if number < 0` let `float("nan")` through; fixed with `math.isfinite` in `validate_positive_number`, plus catching `ValueError` for non-numeric strings. (4) **Stale pooled connections** — after DB restart pooled connections were dead; fixed by `_RetryOnceCursor` retrying the first execute once on a fresh connection, excluding `QueryCanceled`. (5) **Modal position bug** — the `.fade-in` animation with `fill-mode: both` left a transform on `<main>` so `position: fixed` modals were anchored to the document; fixed by `animation-fill-mode: backwards` and a `padding-top` for the topbar stacking context. Pick one, explain symptom → root cause → fix → test/verification.

**L4 · Examiner: “Your report says 97 tests, your repo has 842 — explain.”**
Be precise: the reported figure was the test count at the time of the report/earlier stage; the repository has grown since and the current suite collects **842 test items** (`pytest --collect-only -q`). The last full run result is **834 passed, 7 failed, 1 skipped** — the 7 failures are known pre-existing failures (4 in `tests/test_issue04_rate_limits.py` whose expectations expect 10 attempts while the login limiter is implemented as 5/min; 3 in `tests/test_job_queue_routes.py` ETL-related tests), not new regressions. The project does not claim a coverage percentage because no coverage report was generated. This is also a good place to describe what the tests cover (auth/RBAC, CSRF/rate-limits, API contracts, form endpoints with rollback, E2E flows, OpenAPI parity, frontend mitigations, cache, ETL failure injection) and the hermetic test database guard (`inventory_db_test`, conftest refuses other DB names), which shows the suite is real and trustworthy rather than a number.

**L5 · Examiner: “Tell me something in this project you did not write.”**
Be candid and specific: third-party open-source libraries — Flask, Werkzeug, Jinja2, Flask-Login, Flask-WTF, Flask-Limiter, Flask-Compress, psycopg2, Gunicorn, cryptography (Fernet/PBKDF2), Flask-Migrate/Alembic, pandas, python-dotenv, email-validator, requests, plotly (Python), psutil — and the vendored frontend assets Chart.js + datalabels plugin, Plotly.js, GSAP + ScrollTrigger, Three.js, which are licensed third-party code stored under `app/static/js/vendor/` (no CDN scripts). I did not write PostgreSQL itself, the DataCo dataset (used for seeding via `dataset_service.py`), or the demo credentials. What I wrote is the application: schema/procedures/triggers, ETL, services/repositories/routes, security layers, templates/scripts, cache/idempotency/job queue/backup service, tests and deployment config. The examiner is testing honesty and understanding of the boundary — do not claim vendor libraries, and do explain what you configured (e.g. `max_workers`, CSP nonces for your scripts, `Chart.js` options, Gunicorn flags).

---

# PART L — ANSWER-WRITING FORMAT

Use this 10-part structure for every important viva answer (spoken or written):

1. **Direct answer** — one or two clear sentences.
2. **Concept explanation** — fundamentals, as if the examiner has never heard of it.
3. **Internal working** — step by step what actually happens.
4. **Practical example** — preferably inventory-related.
5. **Architecture/flow** — where it sits in the request/data flow (text table or Mermaid).
6. **InventoryLogix implementation** — file/function/table; say *Implemented / Conceptual / Proposed / Unverified* explicitly.
7. **Code example** — short, explained line by line.
8. **Advantages and limitations** — trade-offs and failure modes.
9. **Examiner follow-up** — 2–3 harder questions with one-line answers.
10. **Ideal viva answer** — a natural spoken paragraph (15–40 seconds).

Model answers for the highest-priority questions follow in Part N.

---

# PART M — INTERACTIVE EXTERNAL VIVA MODE

When you type **`START VIVA`** (or any mode command below), I switch into examiner mode and follow these rules strictly:

1. Ask **exactly one question** per turn.
2. Never reveal the answer before you respond.
3. Wait for your answer.
4. Evaluate out of **10** with this rubric:

| Criterion | Marks |
|---|---:|
| Conceptual understanding | 2 |
| Technical accuracy | 2 |
| Project implementation knowledge | 2 |
| Explanation and clarity | 2 |
| Handling practical scenarios | 2 |
| **Total** | **10** |

5. List: correct points · incorrect statements · missing concepts · any claim that does not match the verified project (e.g. claiming Redis/Prophet/bcrypt).
6. Explain the correct concept in beginner-friendly language.
7. Give an ideal spoken answer.
8. Ask one follow-up question.
9. Increase difficulty gradually: **Beginner → Intermediate → Advanced → Expert → External examiner**.
10. Do not reward confidence: an answer that sounds sure but is wrong gets low marks. If you use a term without understanding it, I will ask you to explain that term.
11. Maintain a **mistake record** for the conversation (topic, what was wrong, follow-up needed) and reuse it in `RETEST WRONG ANSWERS` and `EXPLAIN MY MISTAKES`.

### Commands

| Command | Behaviour |
|---|---|
| `START VIVA` | Begin a complete external viva (all topics, progressive difficulty) |
| `TECHNOLOGY VIVA` | Questions by technology (Python, Flask, Jinja2, JS, PostgreSQL, Psycopg2, security…) |
| `PROJECT VIVA` | Only InventoryLogix-specific implementation questions |
| `MODULE VIVA` | Focus one module (e.g. "MODULE VIVA purchase orders") |
| `SCENARIO VIVA` | Failure/debugging scenarios (root cause → investigate → fix → prevent) |
| `RAPID FIRE` | Short questions, one at a time, fast pace |
| `HARD MODE` | Examiner-level questions (L4–L5), fewer hints |
| `MOCK EXTERNAL` | Realistic complete examination: intro → architecture → tech → module → scenarios → close |
| `RETEST WRONG ANSWERS` | Re-ask concepts you got wrong earlier in this conversation |
| `EXPLAIN MY MISTAKES` | Teach the concepts behind your incorrect answers in detail |

Examination phases for a full viva: **(1)** project introduction (2–3 min), **(2)** architecture + request lifecycle, **(3)** technology fundamentals, **(4)** project implementation per module, **(5)** security, **(6)** concurrency/performance/scaling scenarios, **(7)** testing/deployment, **(8)** limitations and future work. One question at a time throughout.

---

# PART N — FINAL EXAMINATION PREPARATION

## N.1 Priority revision list (24 items) — one-line answers to anchor each

1. **Architecture:** single Flask monolith, layered routes → services → repositories → 78 PostgreSQL stored procedures; one DB; 1 Gunicorn worker × 2 threads; in-process TTL caches; psycopg2 pool of 20.
2. **Why Flask over Django?** Micro-framework, explicit control over raw SQL/stored procedures and extensions (Login, WTF-CSRF, Limiter); smaller surface for a solo project; Django's ORM/admin would be redundant.
3. **Routing & request lifecycle:** `url_map` → before_request hooks (timer, user id, admin timeout) → decorators (login → roles → idempotent) → view → service → `get_cursor` SQL → `render_template`/`api_response` → after_request (static cache header, slow log, security headers).
4. **Jinja2 & `render_template()`:** server-side HTML; `{% extends "base.html" %}`, `{{ csrf_token() }}`, autoescaping; template caching in production requires restart after template edits.
5. **`url_for()` & decorators:** build URLs from endpoints; decorators wrap views for auth/role/idempotency/rate-limit; order matters (`@login_required` first).
6. **Auth & Flask-Login:** session cookie (`_user_id`, `_fresh`, `session_token`); user_loader checks active session in `user_sessions` via `find_by_id_with_session`; no remember cookie; password hashing via Werkzeug (scrypt default).
7. **RBAC:** `users.role` (admin/manager/viewer, CHECK constraint) + `write_roles_required`/`roles_required`/`permission_required`; `job_role` permissions map; admin timeout 30 min; UI hiding is not security.
8. **CSRF & SQL injection:** Flask-WTF global CSRFProtect (form field or `X-CSRFToken`); all SQL parameterised with `%s`, whitelisted sort fields; no string-built SQL.
9. **Psycopg2 & PostgreSQL communication:** `get_cursor()` → pooled connection → `cur.execute("SELECT sp_...(…)")` → `RealDictRow`s; `commit=True` commits, exceptions roll back; `_RetryOnceCursor` retries first execute once on stale connection.
10. **Pool & connection lifecycle:** `ThreadedConnectionPool(min=max=20)`, `getconn` per request stored in `g.db`, `putconn` in `teardown_appcontext`; `PoolError` → dedup alert; `statement_timeout 60s`, `lock_timeout 5s`, UTC.
11. **Transactions & ACID:** `get_cursor(commit=True)` blocks (supplier+products; PO receive + receipt + movement); rollback on any error; DB constraints/triggers enforce consistency.
12. **Inventory data consistency:** stock only changes via `sp_movement_record` (row lock, negative guard, movement insert, stock update in one txn); audit via triggers + `app.current_user_id`.
13. **PO workflow:** `draft → approved (on_order += qty) → in_transit → received (receipt + IN movement)`; cancel rules release unreceived `on_order`; idempotent same-status transition; receive ≤ outstanding.
14. **Movement workflow:** validate type/qty → `sp_movement_record` locks product row → delta (+IN/RETURN/ADJUSTMENT, −OUT) → `Insufficient stock` raise if negative → insert movement → update stock.
15. **Reorder point & EOQ:** alert when `reorder_point > current_stock + on_order`; `deficit = max(0, ROP − (stock + on_order))`; `suggested = max(EOQ, deficit)`; `EOQ = sqrt(2DS/H)` with guards.
16. **JS async:** event loop (call stack, microtasks, macrotasks); Promises/async/await; `fetch` needs explicit `resp.ok`/envelope check; CSRF header; `main.js` guards duplicate submits.
17. **Flask ↔ JS:** SSR pages + JSON API; `fetch('/api/...')` with `X-CSRFToken`; responses `{success, data|error}`; HTTP status codes.
18. **Dashboard data flow:** SQL aggregates (value, reorder, units today, ABC, turnover, slow movers) + Python (health %, savings) → Jinja data attributes/inline JSON (CSP nonce) → Chart.js/Plotly.
19. **Memory & caching:** bounded in-process `TTLCache` (TTL + LRU + per-key rebuild lock + stats); 12 named caches; prefix invalidation on writes; no Redis/Memcached; pagination and streaming for large data.
20. **Race conditions:** row locks (`FOR UPDATE`) in movement/PO procedures; advisory locks for ETL/restore/login-lockout; idempotency reserve-first with unique `(key, user_id)`; optimistic locking not implemented.
21. **Gunicorn/WSGI/Render:** WSGI interface; Gunicorn `run:app --workers 1 --threads 2 --timeout 120 --access-logfile -`; `render.yaml` build/start, env vars, health check `/api/health`, autoDeploy; free-tier cold start; rollback via Render deploy history.
22. **Pytest & debugging:** `create_app("testing")`, `inventory_db_test` guard, test client, fixtures/monkeypatch; 842 collected (834 pass/7 pre-existing fail/1 skip); debugging flow: logs → traceback → DB error type → reproduce → regression test.
23. **Performance & scaling:** facts + caches + indexes today; scaling needs external cache/limiter (Redis), more workers/instances, read replica, partitioning, job queue for heavy work; no load test evidence.
24. **Limitations & future work:** single worker, no HA, no ML forecasting/anomaly, EOQ assumptions, offset pagination, no coverage report, no per-object authorization.

## N.2 Full model answers (10-part format) for must-know questions

### M1. "Why Flask instead of Django?"
1. **Direct answer:** Flask is a microframework that gives me explicit control over SQL, stored procedures and extensions, which matches a project built around PostgreSQL procedures; Django's built-in ORM and admin are redundant here.
2. **Concept:** Flask provides routing, request/response, Jinja2, sessions; everything else is extensions. Django is a "batteries included" framework with ORM, admin, migrations, forms.
3. **Internal working:** Flask builds a `url_map` from blueprints, dispatches to views, integrates Jinja2; Django maps URLs to views via `urls.py`, with an ORM layer between models and DB.
4. **Example:** my supplier + product create needs one transaction across two stored procedures (`sp_supplier_create`, `sp_product_create`) — with Flask I call `get_cursor(commit=True)` and run both on the same cursor; an ORM would fight that pattern.
5. **Flow:** `create_app` → blueprints → services → repositories → `sp_*`.
6. **InventoryLogix:** `app/__init__.py` factory, 14 blueprints (auth, ui, api, ai, openapi, 9 admin), extensions Flask-Login/WTF/Limiter/Compress.
7. **Code:** `@ui_bp.route("/purchase-orders", methods=["POST"])` … `PurchaseOrderRepository.create(payload)` → `sp_po_create`.
8. **Trade-offs:** Flask needs me to assemble extensions and security; Django gives auth/admin free but forces a heavier structure.
9. **Follow-up:** *Why no ORM?* (row locks, procedures, `FILTER`, JSONB, advisory locks are first-class in raw SQL; the repository layer provides mapping). *What did you lose by not using Django?* (no built-in admin; I built admin blueprints myself).
10. **Spoken answer:** *"Django is better when you want an ORM, an admin panel and conventions out of the box. My core logic lives in PostgreSQL stored procedures — row-locked movement recording and PO state transitions — so an ORM would get in the way. Flask let me keep SQL explicit through psycopg2, add exactly the extensions I needed — Flask-Login, Flask-WTF for CSRF, Flask-Limiter — and keep the app small enough to understand completely."*

### M2. "Explain the complete request lifecycle in your app."
1. **Direct answer:** Request → WSGI → Flask routing → before_request hooks → decorators → view → service → psycopg2 cursor → stored procedure → response (Jinja or JSON) → after_request headers → browser.
2. **Concept:** WSGI is the server–app interface; Flask pushes request/application contexts; decorators run inside the view.
3. **Internal working:** (see §8.1 numbered list)
4. **Example:** `POST /movements/new` with an OUT movement.
5. **Flow:** (paste the sequence diagram from §7.3 mentally)
6. **InventoryLogix:** `get_cursor()` sets `app.current_user_id`; `_log_slow` warns > 1 s; `init_security_headers` adds CSP.
7. **Code:** `with get_cursor(commit=True) as cur: cur.execute("SELECT sp_movement_record(%s,...)", (...))`.
8. **Trade-offs:** synchronous end-to-end simplicity; a slow DB blocks one of two threads.
9. **Follow-up:** *Where does rollback happen?* (in `get_cursor`'s `except`); *Where do response headers come from?* (`after_request` hooks; `security/headers.py`).
10. **Spoken answer:** *(narrate §8.1 in the first person, naming the actual hooks and files)*.

### M3. "How does authentication work end-to-end?"
1. **Direct answer:** Login verifies the password with Werkzeug's hash check under a lockout gate, creates a `user_sessions` row and stores its `session_token` in the Flask session; every later request loads the user via Flask-Login and confirms the session is still active.
2. **Concept:** authentication = identity proof; sessions = how the server remembers you; cookies hold only signed session identifiers.
3. **Internal working:** `AuthService.authenticate` → Gate 1 (in-memory failed attempts) → Gate 2 (`sp_check_rate_limit` in `rate_limit_state`) → `sp_auth_start` → `UserRepository.verify_password` → `sp_auth_finish` → `login_user(user)` (no remember) → `session["session_token"]`.
4. **Example:** wrong password 5× in 15 min → account locked with remaining minutes; meanwhile per-IP limiter caps 5 requests/min.
5. **Flow:** (login sequence: form → limiter → AuthService → DB procedures → Flask-Login → cookie).
6. **InventoryLogix:** `app/routes/auth.py`, `app/services/auth_service.py`, `app/repositories/user_repo.py`, `app/extensions.py`, `app/__init__.py` (`user_loader`).
7. **Code:** `login_user(user)` and `user = UserRepository.find_by_id_with_session(uid, token) if token else ...`.
8. **Limitations:** lockout counters are per-account, password policy is basic, no MFA (Proposed).
9. **Follow-up:** *What invalidates a live session?* (logout `sp_session_end`, password reset, admin revoke → `session_active` false → `user_loader` returns None). *Why no `remember` cookie?* (browser-session-only decision).
10. **Spoken answer:** *(narrate steps 1–3 and the invalidation path)*.

### M4. "How do you prevent SQL injection and CSRF?"
1. **Direct answer:** SQL: every query uses `%s` placeholders and parameters; dynamic parts come from whitelists. CSRF: Flask-WTF checks a session-bound token on every unsafe method.
2. **Concept:** injection happens when data becomes code; parameters are sent separately so the DB never parses them as SQL. CSRF happens when a foreign page triggers a logged-in user's write; synchronizer tokens prove the form came from your site.
3. **Internal working:** psycopg2 sends SQL text and bound values over the extended protocol; Flask-WTF's `before_request` hook rejects unsafe requests without a matching token.
4. **Example:** `SELECT ... WHERE sku = %s` with `("X'; DROP TABLE products;--",)` searches for that literal string.
5. **Flow:** form → CSRF token field/`X-CSRFToken` → `CSRFProtect` → view → parameterised `cur.execute`.
6. **InventoryLogix:** `app/security/roles.py`/`validators.py`, `app/extensions.py` (`csrf = CSRFProtect()`), templates `{{ csrf_token() }}`, `purchase_orders.html` fetch header `X-CSRFToken`.
7. **Code:** `cur.execute("SELECT * FROM sp_product_find(%s)", (product_id,))`.
8. **Limitations:** CSP still allows `'unsafe-inline'` for styles; CSRF is disabled only in testing config.
9. **Follow-up:** *Why does hiding a button not stop CSRF or RBAC bypass?* (client-side only); *Where could injection creep in?* (sort column names — whitelisted in `MovementService.list_movements`).
10. **Spoken answer:** *(state both mechanisms and point to files + one code line each)*.

### M5. "Explain your database access layer and connection pool."
1. **Direct answer:** A thread-safe psycopg2 pool of 20 connections is shared per process; a context manager hands out a cursor per operation, sets the audit user id, commits on `commit=True`, rolls back on exceptions and returns the connection at teardown.
2. **Concept:** pooling reuses DB connections; cursor = execution handle; transaction = all-or-nothing unit.
3. **Internal working:** `_get_pool` creates the pooled connection pool keyed by params; `get_connection` checks out `pool.getconn()`, validates/recycles old connections, stores in `g.db`; `_RetryOnceCursor` retries the first execute once on stale connection; `_record_connection_checkin/checkout` track leak detection.
4. **Example:** 20 concurrent DB-bound requests → 21st gets `PoolError` → alert row in `model_monitoring_alerts`.
5. **Flow:** (paste §7.6 mentally)
6. **InventoryLogix:** `app/database/connection.py`; `get_cursor`; `close_connection`; `get_pool_stats()`.
7. **Code:** `with get_cursor(commit=True) as cur: cur.execute("SELECT sp_po_create(%s,...)", (...))`.
8. **Trade-offs:** pool size is per worker; big pool increases DB connections; retry-once only for the first execute.
9. **Follow-up:** *What if a connection is never returned?* (leak: `in_use` reaches pool size; `_CHECKOUT_TIMES` helps detect); *Why `minconn=maxconn=20`?* (avoid churn — DB-039 comment).
10. **Spoken answer:** *(narrate step 3 and the failure path)*.

### M6. "Concurrent stock update — walk me through two workers selling the last unit."
1. **Direct answer:** `sp_movement_record` locks the product row with `SELECT … FOR UPDATE`, validates the new stock, writes the movement and updates stock in one transaction; the second transaction waits on the lock, reads `stock = 0`, and raises `Insufficient stock`.
2. **Concept:** pessimistic locking serializes conflicting writes; READ COMMITTED re-reads the row after the lock is released.
3. **Internal working:** T1: lock → delta −1 → stock 1→0 → insert movement → commit. T2: waits (≤ `lock_timeout` 5 s) → gets lock → sees 0 → `v_stock + v_delta < 0` → `RAISE` → rollback.
4. **Example:** (the §29 example)
5. **Flow:** (App A/B → procedure → row lock → commit/rollback)
6. **InventoryLogix:** `sp_movement_record` in `app/database/procedures.sql`; `MovementService.record` pre-check messages.
7. **Code:** (the SQL snippet in §37 S5)
8. **Limitations:** lock wait bounded by 5 s (fail-fast); high contention on one SKU serializes writes; no queue.
9. **Follow-up:** *Could you do it without the lock?* (`UPDATE products SET current_stock = current_stock - %s WHERE id = %s AND current_stock >= %s` is atomic too — optimistic-style conditional update; the project chose row lock + procedure for validation/audit); *What about two different products?* (no contention; different rows).
10. **Spoken answer:** *(narrate T1/T2)*.

### M7. "What is your caching strategy and why not Redis?"
1. **Direct answer:** In-process TTL+LRU cache (`CacheProxy`) with 12 named caches, read-through `get_or_set` with a per-key lock, and write-driven prefix invalidation; Redis is unnecessary while the deployment is one Gunicorn worker.
2. **Concept:** caching trades staleness risk for speed; TTL bounds staleness; invalidation fixes correctness on writes.
3. **Internal working:** `get` returns value if `time.time() < expiry`, moves the key to the end (LRU), updates hit/miss counters; `set` evicts oldest over `max_entries`; `invalidate(prefix)` deletes matching keys.
4. **Example:** dashboard context cached under `dashboard:YYYY-MM-DD` for 300 s; a movement calls `cache_bust_movements()` clearing products/dashboard/reports/global/eoq/replenishment.
5. **Flow:** write → service/repo → `cache_bust_*` → next read repopulates (`get_or_set`).
6. **InventoryLogix:** `app/utils/cache.py`; `cache_bust_*`; `stats()` for hit/miss.
7. **Code:** `rows = suppliers_cache.get_or_set("list_all", SupplierRepository.list_all)`.
8. **Limitations:** per-process (multiple workers would see different caches); broad invalidations cause cold reads; stale up to TTL if a bust is missed.
9. **Follow-up:** *When does Redis become necessary?* (multiple workers/instances, shared rate-limit counters, shared sessions); *What is a cache stampede and how is it handled here?* (per-key lock in `get_or_set`).
10. **Spoken answer:** *(narrate 1 + 3 + the Redis condition)*.

### M8. "How is your project tested, and what happens when the DB is unavailable?"
1. **Direct answer:** pytest suite (842 collected) using `create_app("testing")` against `inventory_db_test` with a guard that refuses non-test DB names; fixtures create the client/app, monkeypatch is used for failure injection. If the DB is unavailable, pooled connections fail: stale ones are retried once, otherwise requests get 500s; pool exhaustion raises an alert; startup fails fast in production if the DB is not configured.
2. **Concept:** unit/integration tests; failure injection; fail-fast vs retry.
3. **Internal working:** `conftest.py` refuses any DB whose name doesn't end in `_test`, clears `DATABASE_URL`; `_RetryOnceCursor` handles stale connections; `_ensure_database_configured` and `bootstrap_database` raise in production.
4. **Example:** `tests/test_issue03_regressions.py` injects an ETL stage failure with `monkeypatch` and checks the watermark is unchanged and the original error survives the rollback.
5. **Flow:** test → app fixture → client → route → DB test DB → cleanup.
6. **InventoryLogix:** `tests/conftest.py`, `tests/test_form_endpoints.py`, `tests/test_api.py`, `tests/test_roles.py`, `tests/test_issue03_regressions.py`, `tests/test_frontend_mitigations.py`, `tests/test_openapi_contract.py`.
7. **Code:** `client = app.test_client(); resp = client.post("/suppliers", data={...}); assert resp.status_code == 302`.
8. **Limitations:** 7 pre-existing failing tests; no coverage report; no load test.
9. **Follow-up:** *How do you test a cache bust?* (set a key via `get_or_set`, call the mutation, assert `get(...) is None`); *How do you test a concurrency race?* (integration tests serializing/ordering, `FOR UPDATE` behaviour is PostgreSQL's guarantee; a two-thread test can be added — mention honestly if not present).
10. **Spoken answer:** *(combine 1 and 4)*.

## N.3 Last-minute revision notes (crisp facts)

- **Entry:** `run.py` → `create_app()`; dev debug server; prod Gunicorn `run:app --workers 1 --threads 2 --timeout 120`.
- **Blueprints:** auth, ui (34 routes), api (28), ai (0 routes), openapi (`/api/openapi.json`), 9 admin blueprints (33 routes).
- **DB:** 36 tables; 78 `sp_*`; 11 trigger functions; pool 20; `statement_timeout` 60 s; `lock_timeout` 5 s; UTC; `_RetryOnceCursor` retry once; ETL advisory lock `_ETL_LOCK_KEY`.
- **Security:** Werkzeug password hashing (scrypt default); no remember cookie; CSRF global; login 5/min, register 5/min, reset 5/hour, check-* 30/min, default 200/min; lockout 5 fails / 15 min (memory + `rate_limit_state`); admin timeout 30 min; CSP nonce; HSTS when secure cookies; TRUSTED_HOSTS; `TRUST_PROXY` off by default.
- **Idempotency:** `@idempotent()`; headers `Idempotency-Key`/`X-Idempotency-Key` or hidden field; table `idempotency_keys` unique `(key, user_id)`; replay header `Idempotency-Replayed: true`; 409 in progress.
- **EOQ:** `sqrt(2DS/H)`; guards None for missing/invalid; total cost `(D/Q)S + (Q/2)H`; suggested replenishment `max(EOQ, deficit)`; deficit `max(0, ROP − (stock + on_order))`.
- **Reorder alert SQL:** `reorder_point > current_stock + on_order` (and `reorder_point > 0`, `deleted_at IS NULL`).
- **PO state machine:** draft→approved/cancelled; approved→in_transit/cancelled; in_transit→received/cancelled; approve adds on_order; cancel releases unreceived remainder; receive = receipt + IN movement.
- **Movement types:** IN, OUT, ADJUSTMENT, RETURN; ADJUSTMENT is additive; OUT is negative; row lock inside `sp_movement_record`.
- **Caches (TTL):** products/suppliers/dashboard/users/replenishment_dashboard 300 s; reports 3600 s; global/eoq/landing 600 s; monitoring 60 s; api 120 s; replenishment_alerts 180 s; all in-process.
- **ETL:** 4 stages (dim_dates → dims SCD2 → movement facts → inventory facts), per-stage commits, watermark advances at the end, advisory lock single run.
- **Tests:** 842 collected; 834 pass, 7 fail (4 rate-limit expectations, 3 job-queue ETL), 1 skip; `inventory_db_test` guard.
- **Env:** `SECRET_KEY` required; `DATABASE_URL` or DB_*; `RESEND_API_KEY` + SMTP fallback; `MAIL_FROM`; `PASSWORD_RESET_TTL_MINUTES=5`; `BACKUP_ENCRYPTION_KEY`; `JOB_QUEUE_ENABLED` default off; `RUN_ETL_ON_STARTUP`.
- **Not implemented (say it clearly):** Redis/Memcached/Flask-Caching; Prophet/ARIMA/Isolation Forest/SPC; optimistic locking; multi-location per SKU; per-object authorization; load-test numbers; coverage percentage.
- **Numbers not to invent:** concurrency capacity, latency, coverage %, "AI accuracy".

## N.4 Live demonstration script (8–10 minutes)

1. **Landing (`/`, logged out):** mention real dataset stats rendered from DB, 3D background (`auth-bg.js` Three.js module), reduced-motion support, "Get started"/"Log in".
2. **Login (`/auth/login`):** show demo credentials; explain lockout (5 fails/15 min) and rate limit 5/min; login as `admin` → redirect to dashboard.
3. **Dashboard (`/`):** point at KPIs (inventory value, reorder risk, units moved today, stock health, AI savings) and say how each is computed; open DevTools → show CSP header and nonce; mention cache TTL 300 s.
4. **Inventory (`/inventory`):** filter; create a product with an invalid SKU first (validation flash), then a valid one; mention `sp_product_create`, cache bust.
5. **Movements (`/movements/new`):** record OUT larger than stock → negative-stock rejection (from procedure); record valid OUT → show updated stock; open `/movements` to show the ledger row.
6. **Reorder/Replenishment (`/replenishment/alerts`):** show deficit, EOQ, suggested quantity; create a draft PO from a candidate (supplier required).
7. **Purchase Orders (`/purchase-orders`):** show supplier → product filtered dropdown (`/api/products/by-supplier/<id>`); approve → in_transit (Receive button appears only for in_transit) → receive → points in receipt history and an IN movement appears in the ledger.
8. **EOQ calculator (`/eoq-calculator`):** compute an example; say formula and that `calculate_eoq` guards invalid inputs.
9. **Reports (`/reports`):** mention star-schema fact tables and `reports_cache`; show a filter.
10. **Monitoring (`/monitoring`):** ETL state and DB stats; "Run ETL" uses advisory lock. Mention `/api/health` and Render deployment (1 worker/2 threads).
11. **Security close:** log out; show `/admin` is forbidden for a manager/viewer; mention CSRF token in forms and parameterised SQL.

## N.5 Mock external viva (examiner asks → you answer in 2–4 sentences)

1. **"Tell me about your project."** → Part A Q1 spoken answer.
2. **"Why Flask?"** → N.2 M1.
3. **"Show me where stock is updated."** → `sp_movement_record`; row lock; same transaction as movement insert; triggers write audit.
4. **"What if two users do that at the same time?"** → N.2 M6.
5. **"Why not store stock in Python?"** → multiple workers/processes would disagree; DB is the single authority; locks/transactions live in PostgreSQL.
6. **"What is EOQ and where is it?"** → formula; `app/utils/helpers.py::calculate_eoq`; `EOQService`; `max(EOQ, deficit)` in `replenishment_service.py`.
7. **"What is your caching layer?"** → N.2 M7; explicitly "in-process TTL cache, not Redis".
8. **"How do you prevent SQL injection?"** → N.2 M4.
9. **"What happens when the pool is full?"** → `PoolError` → `_alert_pool_exhausted` → 500; `get_pool_stats()`; pool size 20.
10. **"How is your project deployed?"** → Render blueprint; `render.yaml`; Gunicorn 1 worker 2 threads timeout 120; health check `/api/health`; autoDeploy; rollback via deploy history.
11. **"How do you know it works?"** → 842 collected tests, describe 3; `836`? *say the verified numbers you ran*: 834 passed / 7 known pre-existing failures / 1 skipped; no coverage claim, no load test.
12. **"What is missing in your project?"** → §4 Q15 list; mention forecasting/anomaly as Proposed with how they would integrate (§25).
13. **"Why did you use stored procedures instead of writing SQL in Python?"** → atomic row-locked invariants, centralised business rules, audit triggers, fewer round trips; trade-off: harder to version/test in Python, applied via SQL files.
14. **"Why is your project a monolith?"** → §6 last paragraphs.
15. **"Any question for me?"** → Have one ready: *"Sir, for multi-worker scaling would you prioritise moving the cache and limiter to Redis first or adding a read replica for reports first?"* (shows awareness of the real bottleneck).

---

*End of guide. Type `START VIVA` (or any mode command from Part M) when you want to begin the interactive examination.*

