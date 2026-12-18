# InventoryLogix — Inventory Logistics Optimization Dashboard

A full-stack Flask + PostgreSQL application for warehouse stock management with
**real-time CRUD**, **EOQ optimization**, **REST API**,
**data warehouse ETL**, **automated data feed generator**, and an **auth-protected**
UI built on a unified futuristic dark-mode design with glassmorphism, GSAP animations,
and Three.js 3D backgrounds.

---

## Highlights

- **Authentication** — Flask-Login with hashed passwords, role-based access
  (`admin`, `manager`, `viewer`), CSRF protection via Flask-WTF, per-request
  CSP nonces, session fingerprinting, account lockout (5 failed attempts → 15 min),
  and rate-limited auth endpoints. Self-registration always creates a **viewer**
  account; write access is restricted to `admin`/`manager`.
- **Database** — PostgreSQL with 84+ stored procedures, 8 trigger functions,
  SCD Type 2 data warehouse dimensions + fact tables, and a full ETL pipeline.
  Schema bootstrap + seeding run automatically on first start.
- **Real data** — seeded from the **DataCo SMART SUPPLY CHAIN** dataset
  (180,000+ real transactions): 118 products with real demand / ordering /
  holding costs (used for EOQ) and up to 150 suppliers. Deterministic synthetic
  catalogue when the dataset file is absent.
- **REST API** — `/api/products`, `/api/suppliers`, `/api/movements`,
  `/api/eoq/calculate`, `/api/health`, `/api/data-refresh`. Consistent JSON
  envelope with success/error codes.
- **EOQ optimization** — per-product economic order quantity calculator with a
  live result panel and a per-product EOQ table. The table is cached (busted on
  product CRUD) to keep the page fast.
- **Data warehouse** — ETL pipeline populates `dim_product`, `dim_supplier`,
  `dim_date`, `fact_inventory_daily`, and `fact_movement_monthly`. Stock walk
  clamping ensures inventory accuracy. Warehouse monitoring dashboard at
  `/monitoring`.
- **Data feed generator** — `DataFeedService` generates synthetic IN/OUT
  movements with circuit breakers (stock violations ≥5, FK violations ≥3,
  error rate >1%), dry-run mode, and safe quantity generation
  (OUT qty ≤ current stock). Manual **Data Refresh** button in the
  menu bar triggers immediate feed generation via `/api/data-refresh`.
  (pg_cron 5×/day scheduling removed; run on demand or from external scheduler.)
- **Security** — CSP nonces on all inline scripts + import maps, per-request
  nonce generation, password hashing, parameterised SQL, rate limiting, audit
  logging, account lockout, secure session cookies, and soft-validated forms.
- **Performance** — cached context processor (60s), Plotly loaded only on the
  dashboard (3.5MB locally vendored), dashboard queries batched (14→11), reports cache
  TTL 1 hour, dashboard cache TTL 5 min, Intelligence product list + EOQ table
  cached, ETL rebuilds non-blocking.
  Heavy report sections (category breakdown + KPIs, 30-day movement series,
  top SKUs) query the **star-schema fact tables** (`fact_movement_daily` +
  dimensions) instead of raw `movements` scans.
- **UI** — unified futuristic dark-mode design with glassmorphism panels, GSAP
  entrance animations, Three.js 3D wave + particle background, Chart.js /
  Plotly charts with theme-aware datalabels, SVG sparklines, dark/light theme
  toggle, and toast notifications.
- **Inventory filters** — category and warehouse are **multi-select checkbox
  dropdowns** (same pattern as Reports) with an **Apply** button (Enter in the
  search box applies too) and a **Reset** link. `sp_product_list` filters via
  `= ANY(string_to_array(…, ','))` — comma-separated multi-select, fully
  backward compatible with single values.
- **Session policy** — login sets **only a browser-session cookie** (no
  persistent remember-me cookie): closing the browser always ends the login
  and requires signing in again, for all roles.

---

## Project Structure

```
.
├── app/
│   ├── __init__.py              # Application factory + context processor
│   ├── extensions.py            # Flask-Limiter and other extensions
│   ├── models.py                # Flask-Login user model
│   ├── config/                  # Environment-driven configuration
│   │   └── settings.py          # Config classes (base/production/testing)
│   ├── database/
│   │   ├── schema.sql           # Operational tables + star schema + RLS
│   │   ├── procedures.sql       # 84+ stored procedures (all CRUD)
│   │   ├── triggers.sql         # 8 trigger functions (validation + audit)
│   │   ├── warehouse.sql        # SCD Type 2 dims + fact tables
│   │   ├── etl_procedures.sql   # ETL + monitoring procedures
│   │   ├── etl.py               # ETL pipeline + stock walk clamping
│   │   ├── seed.py              # Demo data seeding (DataCo / synthetic)
│   │   ├── connection.py        # Pool management + lazy health-check + bootstrap
│   │   └── migrations/          # Schema + data migrations (Alembic)
│   ├── monitoring/              # System alert generation + dedup
│   │   └── alerts.py            # ETL/backup/pool failure alerts
│   ├── repositories/            # SQL CRUD per entity
│   │   ├── product_repo.py      # products (via sp_product_list)
│   │   ├── movement_repo.py     # movements
│   │   ├── supplier_repo.py     # suppliers
│   │   ├── po_repo.py           # purchase orders
│   │   ├── warehouse_repo.py    # star-schema warehouse analytics
│   │   ├── user_repo.py         # users + sessions
│   │   ├── settings_repo.py     # per-user settings
│   │   ├── notification_repo.py # notifications
│   │   ├── monitoring_repo.py   # system alerts
│   │   └── audit_repo.py        # audit log
│   ├── services/                # Business logic
│   │   ├── auth_service.py      # Authentication + lockout + session tracking
│   │   ├── product_service.py   # Product validation + orchestration
│   │   ├── movement_service.py  # Movement recording
│   │   ├── supplier_service.py  # Supplier creation
│   │   ├── eoq_service.py       # EOQ table + EOQ calculations
│   │   ├── data_feed_service.py # Data feed generator + circuit breakers
│   │   ├── monitoring_service.py # System alert persistence + retention
│   │   ├── notification_service.py # Alert checks + bulk inserts
│   │   ├── settings_service.py  # Per-user settings
│   │   ├── dataset_service.py   # DataCo dataset import
│   │   └── mailer.py            # Resend + SMTP reset emails
│   ├── routes/                  # Flask blueprints
│   │   ├── auth.py              # /auth/* (login, register, reset, logout)
│   │   ├── ui.py                # Main pages (dashboard, inventory, reports, …)
│   │   ├── api.py               # /api/* REST endpoints
│   │   └── ai.py                # /ai/* blueprint (sensitivity endpoint removed)
│   ├── security/                # Validators, CSP headers, roles
│   │   ├── validators.py        # Input validators (SKU, email, password, …)
│   │   ├── headers.py           # CSP + security header after_request
│   │   └── roles.py             # write_roles_required decorator
│   ├── utils/                   # Helpers
│   │   ├── cache.py             # Unified TTLCache + cache_bust_* hooks
│   │   └── helpers.py           # EOQ formula, format_money, …
│   ├── templates/               # Jinja2 templates
│   │   ├── base.html            # Shared layout + CDN scripts + theme init
│   │   ├── landing.html         # Public landing page
│   │   ├── auth/                # login / register / forgot / reset
│   │   ├── errors/              # 400 / 401 / 403 / 404 / 422 / 429 / 500
│   │   └── …                    # dashboard, inventory, reports, monitoring, …
│   └── static/
│       ├── css/
│       │   ├── style.css        # Main app styles (~3800 lines)
│       │   ├── landing.css      # Landing page + theme tokens
│       │   └── ai-features.css  # EOQ + shared feature styles
│       ├── js/
│       │   ├── auth-bg.js       # Three.js 3D background (all pages)
│       │   ├── dashboard-3d.js  # Dashboard panel tilt + chart animation
│       │   ├── saas-animations.js  # GSAP entrance animations
│       │   ├── ai-features.js   # EOQ calculator + shared UI helpers
│       │   ├── main.js          # IntersectionObserver, toast, theme
│       │   └── landing.js       # Landing page animations
│       └── img/                 # favicon.svg, logo.svg, landing/ (real app screenshots)
├── migrations/                  # Alembic migration system
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 001_initial.py
│       ├── 002_critical_fixes.py
│       └── 003_enable_rls.py
├── docs/                        # Documentation
│   ├── Testing.md               # Test plan + code + results
│   └── project-analysis/        # Academic reports (architecture, business, …)
├── tests/                       # pytest suite
│   ├── conftest.py              # Fixtures (app, client, auth_client)
│   ├── test_api.py              # REST API contract
│   ├── test_data_feed.py        # Data feed generator + circuit breakers
│   ├── test_auth.py             # Auth flows
│   ├── test_password_reset_flow.py # Password reset tokens + emails
│   ├── test_cache.py            # TTLCache + bust hooks
│   ├── test_etl.py              # ETL pipeline / warehouse
│   ├── test_notifications.py    # Notification API
│   ├── test_reports_fact.py     # Reports fact-table endpoints
│   ├── test_roles.py            # Role-based access control
│   ├── test_security.py         # Validators, headers, rate limiting
│   └── test_services.py         # Service-layer validation
├── run.py                       # Entry point
├── migrate.py                   # Alembic helper CLI (migrate.py etl)
├── alembic.ini                  # Alembic config
├── render.yaml                  # Render Blueprint
├── requirements.txt
├── .env.example                 # Environment template
└── README.md
```

---

## Quick start

### 1. Install dependencies

```bash
python -m venv myvenv
myvenv\Scripts\activate            # Windows
pip install -r requirements.txt
```

### 2. Configure environment

Copy `.env.example` to `.env`:

```
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/inventory_db
SECRET_KEY=replace-this-with-a-random-50-char-string
FLASK_ENV=development
```

### 3. Run the Flask app

```bash
python run.py
# open http://localhost:5000
```

Schema (including the auth tables/functions) is applied and seeded automatically on first run; existing databases get the auth objects repaired once per process at startup. Demo credentials:

| User    | Password    | Role    |
|---------|-------------|---------|
| viewer  | Viewer@123  | viewer  |

### 4. Password reset

- **Resend configured** (`RESEND_API_KEY`) — branded HTML email with inline
  logo and single-use reset link, sent over HTTPS (works when SMTP ports are
  blocked). `MAIL_FROM` must be a sender on a domain verified at
  `resend.com/domains`; until then Resend only accepts `onboarding@resend.dev`
  and only delivers to the account owner's address.
- **SMTP fallback** (`SMTP_HOST`) — used when `RESEND_API_KEY` is empty.
- **Neither** — reset link shown directly on the confirmation page (dev mode).

---

## Deploying to Render

1. Push to GitHub.
2. Render dashboard → **New + → Blueprint** → pick repo → **Apply**.
3. Render creates a PostgreSQL database + web service automatically.
4. First boot applies schema + auth SQL + seeds demo data.

`autoDeploy: true` redeploys on every push to `main`.

- **Backups**: Render managed PostgreSQL provides daily backups + PITR;
  `system_backups` table tracks app-level backup metadata. Verify RPO/RTO
  expectations before production launch.
- **Known accepted tradeoffs**: `audit_log.target_id` is polymorphic (no FK —
  dangles after hard deletes, acceptable for audit history);
  `dim_product.supplier_id` is a bare INTEGER (SCD2 history table — an FK
  would break historical rows).

---

## Performance

| Area | Before | After |
|------|--------|-------|
| Context processor | 1 DB query per page load | Cached 60s (global key) |
| Plotly bundle | Loaded on every page (~3.5MB) | Loaded only on the dashboard |
| Dashboard queries | 14 sequential | 11 (batched product agg + merged top demand/sales) |
| Dashboard cache | 60s TTL | 300s TTL (5 min) |
| Reports heavy sections | Raw `movements` scans | Star-schema fact tables (`fact_movement_daily` + dims) |
| Reports cache | 300s TTL | 3600s TTL (1 hour) — cold `/reports` ≈7s once, then ≈0.6s |
| Intelligence pages | 100-product query every load | Cached product list (`ai_product_list`) |
| EOQ calculator | Per-product table query every load | Cached (`eoq_table`) |
| ETL rebuild | Synchronous (10-60s block) | Non-blocking thread |
| DB connections | `SELECT 1` ping per request | Lazy health-check + stale-connection retry |
| Bootstrap | Full schema init on every first boot | Skipped when schema exists (1 `SELECT`); auth SQL is re-applied once per process |

---

## Security

- **CSP nonces** — per-request nonces on all inline scripts + import maps; no
  `unsafe-inline` for scripts.
- **Account lockout** — 5 failed attempts → 15 minute lock with threading lock.
- **Session cookies** — `Secure`, `HttpOnly`, `SameSite=Lax` by default;
  `SESSION_COOKIE_SECURE` true in production. **No persistent remember-me
  cookie**: login sets only the browser-session cookie, so closing the
  browser always ends the session and re-opening requires re-login.
- **Password reset tokens** — single-use, TTL-based, only shown in the UI when
  email delivery fails (so a broken email setup still lets the user in).
  Failed Resend requests never log the API key (redacted to `re_***`).
- **Role-based access** — `viewer` is read-only; write routes restricted to
  `admin`/`manager`.
- **Rate limiting** — Flask-Limiter on auth (5/min login, 5/min register,
  5/hour reset-password; forgot-password is unlimited), API writes (30/min),
  movements (60/min).
- **Parameterised SQL** — psycopg2 `%s` placeholders everywhere; all CRUD
  goes through stored procedures.
- **Audit log** — every mutating call writes to `audit_log`.
- **HTTP headers** — `X-Content-Type-Options`, `X-Frame-Options`,
  `Referrer-Policy`, `Permissions-Policy`, CSP.
- **Error pages** — user-safe pages for 400, 401, 403, 404, 422, 429, 500.

---

## Database

### Operational tables
`users`, `suppliers`, `products`, `movements`, `purchase_orders`, `audit_log`,
`model_monitoring_alerts`, `user_settings`, `etl_state`

### Stored procedures (84+)
All CRUD goes through `sp_*` functions to prevent SQL injection. Examples:
`sp_product_list`, `sp_movement_create`, `sp_po_update_status`,
`sp_settings_upsert_batch`.

### Triggers
- `trg_validate_movement` — validates product FK, prevents negative stock on
  OUT/ADJUSTMENT. (SKU is read from `products`, not stored on `movements`.)
- `trg_audit_*` — audit log triggers on products, suppliers, movements, POs.

### Data warehouse (Alembic-managed)
- `dim_product` (SCD Type 2), `dim_supplier`, `dim_date`
- `fact_inventory_daily`, `fact_movement_monthly`
- ETL pipeline: `python migrate.py etl` or `/monitoring` → Run ETL

---

## Background job worker (optional)

By default, background work (warehouse ETL, backup restore, scheduled audit
reports) runs on per-request daemon threads. Setting `JOB_QUEUE_ENABLED=1`
switches those routes to a persistent PostgreSQL job queue (`job_queue` table):

```bash
# .env
JOB_QUEUE_ENABLED=1
```

With the flag on, an in-process worker thread starts automatically with the
app (polls every 5 s). For a dedicated worker process instead, run:

```bash
python -m app.worker
```

**⚠️ pg_cron hosts:** if the `job-queue-processor` schedule exists, unschedule
it when the flag is on — it only MARKS jobs `running`, it never executes them:

```sql
SELECT cron.unschedule('job-queue-processor');
```

If it is left scheduled, rows it marks `running` sit until the worker's
stale-requeue rescues them after 10 minutes. The `job-queue-cleanup` and
backup-enqueue schedules stay.

**Stale jobs:** a job stuck `running` for more than 10 minutes (killed worker,
OOM, deploy) is requeued on the next tick (`attempts + 1`) or moved to `dead`
once `max_attempts` is reached. Unset the flag + restart to return to the
legacy threading behavior (stray `pending` rows are inert).

---

## Data feed generator

`DataFeedService` (`app/services/data_feed_service.py`) generates synthetic
IN/OUT movements through `MovementService.record()`, so every row goes through
the same stored procedure and trigger validation as manual entry.

- **Safety** — OUT quantities never exceed current stock; IN quantities are
  capped by `DATA_FEED_MAX_QUANTITY`; each run is bounded by
  `DATA_FEED_MAX_TOTAL`.
- **Circuit breakers** — a run aborts when stock violations reach 5, FK
  violations reach 3, or the error rate exceeds 1%.
- **Dry run** — `DATA_FEED_DRY_RUN=true` logs the planned movements without
  committing them.
- **Scheduling** — pg_cron scheduling removed. To run periodically, enqueue
  `generate_data_feed` jobs from an external scheduler (cron, systemd, etc.)
  or call `DataFeedService.run()` directly from a script/cron.
- **Manual run** — the menu-bar **Data Refresh** button POSTs
  `/api/data-refresh`, which runs the data feed synchronously and returns
  the result immediately.

| Variable | Default | Purpose |
|----------|---------|---------|
| `RUN_DATA_FEED` | `false` | Enables direct feed runs (CLI/service); job-queue runs are always enabled |
| `DATA_FEED_CHUNK_SIZE` | `50` | Products processed per batch |
| `DATA_FEED_MAX_PER_PRODUCT` | `3` | Movements per product per run |
| `DATA_FEED_MAX_QUANTITY` | `50` | Max units per IN movement |
| `DATA_FEED_MAX_TOTAL` | `100` | Max movements per run |
| `DATA_FEED_DRY_RUN` | `false` | Log without committing |

---

## REST API

| Method | Endpoint                          | Description                       |
|--------|-----------------------------------|-----------------------------------|
| GET    | `/api/health`                     | Liveness probe                    |
| GET    | `/api/products`                   | Paginated product list            |
| GET    | `/api/products/<id>`              | Product detail                    |
| GET    | `/api/products/by-supplier/<id>`  | Products of one supplier          |
| POST   | `/api/products`                   | Create product                    |
| PUT    | `/api/products/<id>`              | Update product                    |
| DELETE | `/api/products/<id>`              | Delete product                    |
| GET    | `/api/suppliers`                  | Supplier list                     |
| POST   | `/api/suppliers`                  | Create supplier                   |
| POST   | `/api/movements`                  | Record a stock movement           |
| GET    | `/api/movements/recent?days=14`   | Daily movement totals             |
| POST   | `/api/eoq/calculate`              | Run EOQ math on supplied params   |

---

## UI Tour

1. **Landing** — `/` — public marketing page over the 3D wave background
   (untouched): asymmetric hero with a real screenshot of the dashboard and a
   cinematic title-card entrance (scroll-scrubbed exit, honours
   `prefers-reduced-motion`), dataset spec strip, bento feature grid using real
   app screenshots, live control-tower chart and counters, workflow ribbon, EOQ
   plate, and **Log in / Get started**.
2. **Login / Register** — `/auth/*` — corporate card with demo credentials.
3. **Dashboard** — `/` — KPI cards (stock health, AI savings YTD, reorder
   count), inventory mix, stock movement chart, reorder queue, top demand/sales,
   warehouse profile, ABC analysis, stock turnover, slow movers, 3D panel tilt.
4. **Inventory** — `/inventory` — searchable, paginated table with **multi-select
   category/warehouse filters**, single-select stock status, CSV export, Apply /
   Reset controls.
5. **Reorder alerts** — `/reorder-alerts` — severity-sorted cards with
   "Mark ordered" action.
6. **Suppliers** — `/suppliers` — cards with reliability and lead time. Adding a
   supplier requires at least one product row (same fields as the product form);
   the products are linked to the new supplier. Supplier names are unique
   (case-insensitive) among active rows; product names may repeat across
   suppliers. The modal is compact and its submit button stays pinned in the
   footer, so the form never has to be scrolled.
7. **Purchase orders** — `/purchase-orders` — kanban board by status. The create
   form lists only the products of the selected supplier, and the server
   rejects a product that belongs to a different supplier.
8. **Warehouses** — `/warehouses` — capacity tiles.
9. **Reports** — `/reports` — 5 tabs (Executive Summary, Warehouse Analytics,
   Procurement & Suppliers, Sales Performance, Inventory Health) with 15+
   interactive charts, filterable by warehouse/category/date range.
10. **EOQ calculator** — `/eoq-calculator` — live form, per-product table,
    theme-aware datalabels.
11. **Monitoring** — `/monitoring` — DB stats, ETL status, daily logins,
    warehouse health, Run ETL button (non-blocking).
12. **Settings** — `/settings` — per-account preferences, recommendation &
    reorder defaults, alert thresholds (admin/manager only).
13. **Help / Contact** — `/help`, `/contact` — FAQ and support form.

**Menu-bar controls:** **Theme toggle** (sun/moon icon, persisted to
localStorage) and **Data Refresh** (enqueues a data feed run via
`/api/data-refresh`, with spinner + toast feedback).

Dark/light theme toggle saved to localStorage. All pages have themed scrollbars,
GSAP entrance animations, and the Three.js 3D wave background.

---

## Tests
```bash
pip install pytest
pytest
```
Covers auth flow, password reset, role-based access, REST API, security helpers,
service-layer validation, caching, ETL, the reports fact-table endpoints
(`tests/test_reports_fact.py` — verifies 200 OK, fact-table SQL execution,
and dimension-table joins when filters are applied), and the data feed
generator (`tests/test_data_feed.py` — safe quantities, dry-run, circuit
breakers).


## Known Limitations
- **ETL watermark semantics (DB-005/006):** stages commit individually with
  idempotent `ON CONFLICT DO NOTHING` reloads, so a failed run replays safely.
  A full rebuild can show one cycle of cross-fact skew that self-heals on the
  next run (`_validate_warehouse_consistency` is the backstop). Intentional.
- **Per-process login lockout (DB-007):** failed-login counters live in process
  memory, so the threshold multiplies per worker. Keep `WORKERS=1` (current
  Render setup); a shared store (DB table) is a follow-up.
- **Accepted as-is (DB-015/016):** ETL state keys are negligible in size; the
  seed-time trigger disable is dev-only and wrapped in `try/finally`.
- **Cache invalidation granularity (DB-017):** `cache_bust_products()` clears
  five caches — correctness-safe (cold reads only), but a keyed invalidation
  scheme is a perf follow-up.
- **Backups (DB-018):** rely on managed Postgres daily backups + PITR — enable
  PITR and run a quarterly restore test before any production data matters.
- **Timezones (DB-019):** all app code uses naive UTC timestamps (`_utcnow()`);
  set `TZ=UTC` in production. A mass `TIMESTAMPTZ` migration is deferred.
- **Immutable SKUs (DB-020):** SKU is the warehouse key for `dim_product` and
  has no update path; add `product_id` to `dim_product` if SKUs ever become
  mutable.
- **Soft delete (GAP-020 phases 1+2):** soft-deleted movements/POs are hidden
  from list views AND excluded from analytics/dashboard/reports/ETL. Historical
  fact-table rows retain pre-phase-2 contributions (ETL is incremental).

### Changelog
- **2026-12-16 — Resend email transport:** replaced SendGrid with the Resend
  HTTP API (`RESEND_API_KEY`, `MAIL_FROM`), inline logo via `content_id`,
  whitespace-stripped API key, key-redacted failure logs, SendGrid dependency
  removed; SMTP remains the fallback.
- **2026-12-16 — Data feed + EOQ cleanup:** automated data feed generator
  (job-queue task, pg_cron 5×/day, circuit breakers, dry-run, safe quantities),
  manual **Data Refresh** button and `/api/data-refresh`, menu-bar **theme
  toggle** replacing the notification bell, solid glass dropdown panels,
  password-reset token/rate-limit fixes (login 5/min, reset 5/hour,
  forgot-password unlimited), and the EOQ 3D sensitivity surface + cost-curve
  chart removed (calculator and per-product table stay).
- **2026-12-17 — Data feed scheduling removed:** pg_cron 5×/day schedules deleted;
  data feed now runs on-demand via **Data Refresh** button or external scheduler.
- **2026-10-18 — Feature removal (forecast/anomaly):** Demand Forecasting and
  Anomaly Detection were removed end-to-end (routes, services, ML modules,
  templates, JS/CSS, tests, requirements). The seven feature tables were
  dropped via Alembic migration `20261018_drop_forecast_tables`. The EOQ
  calculator and the system-alert backbone (ETL/backup/pool failure alerts)
  remain.
- **2026-09-25 — DB integrity fixes (D-1…D-8):** atomic `sp_movement_record`
  (row lock + stock guard, no lost updates or negative stock), PO state machine
  `sp_po_transition` (valid transitions only, idempotent receive, stock/`on_order`
  effects), DB-level unique SKU constraint with duplicate-create mapping to
  `ProductError` (no more 500s), soft supplier delete with `deleted_at IS NULL`
  visibility filters, `ON CONFLICT` upserts + dedup unique indexes for
  `anomaly_log`/`forecast_cache`, partial product-list index, and the stale-session
  cleanup trigger attached on `user_sessions`. Shipped in both the SQL files and
  Alembic migration `20260925_db_integrity_fixes` (dual-apply), covered by
  `tests/test_db_integrity_fixes.py`.


## License
This codebase is part of an MCA mini-project. Use freely within your
organisation.
