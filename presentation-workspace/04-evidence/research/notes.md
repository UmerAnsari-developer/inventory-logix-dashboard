# External technology research notes — Agent 04

**Purpose:** background/context for the presentation's technology claims.
**Rule applied:** every note below is **external context only** — it describes what the
technology is supposed to do, *not* what InventoryLogix actually does. Anything claimed
about this project must be backed by source/DB/test evidence in
`../evidence-register.md`, never by these notes.

Access date for all external sources: **2026-12-14**.

---

## N1. Flask (Python micro-framework) — *external context only*

- **Source:** Flask official documentation — https://flask.palletsprojects.com/ (Pallets Projects)
- **Claim supported (external):** Flask is a lightweight WSGI web framework that provides
  routing, request/response handling, templating (Jinja2), sessions and extension
  integration; the application-factory pattern (`create_app()`) is the documented way to
  build larger applications.
- **Why it matters here:** the project uses an application factory
  (`app/__init__.py` → `create_app()`), blueprints, Flask-Login sessions,
  Flask-Limiter rate limiting and Flask-Migrate/Alembic.
- **Evidence that THIS project uses it:** `requirements.txt` (`flask>=3.0`, `flask-migrate`,
  `flask-login`, `flask-wtf`, `flask-limiter`), `run.py`, `app/__init__.py:286-302`
  (blueprint registration) — see register rows R-01…R-04.
- **Status:** external context only.

## N2. PostgreSQL stored procedures (`CREATE FUNCTION` / `sp_*`) — *external context only*

- **Source:** PostgreSQL 16+ documentation, "Chapter 38. Programming Language SQL" /
  "CREATE FUNCTION" — https://www.postgresql.org/docs/current/sql-createfunction.html
- **Claim supported (external):** PostgreSQL stores user-defined functions in the
  catalogue (`pg_proc`); `SQL`-language functions run inside the database and are the
  usual vehicle for encapsulating multi-statement CRUD with validation and RAISE NOTICE /
  EXCEPTION messages.
- **Why it matters here:** InventoryLogix routes all CRUD through `sp_*` functions so
  parameterisation and validation live in the database.
- **Evidence that THIS project uses it:** `app/database/procedures.sql`
  (90 `CREATE FUNCTION` statements / 82 unique names — verified by text scan, 2026-12-14),
  live catalogue count `sp_*` = 128 in the dev database (pg_proc query, 2026-12-14).
  See register rows R-10, R-11.
- **Status:** external context only.

## N3. SCD Type 2 (Slowly Changing Dimension) — *external context only*

- **Source:** Ralph Kimball / data-warehouse literature; common warehouse-modelling
  definition (dimension rows carry `valid_from` / `valid_to` so history is retained
  instead of overwritten).
- **Claim supported (external):** SCD2 keeps one row per *version* of a dimension member,
  closed by setting `valid_to`, so historical facts can be joined to the attribute values
  that were true at the time.
- **Why it matters here:** the warehouse keeps `dim_product_scd`, `dim_supplier_scd`,
  `dim_warehouse_scd` with `valid_from`/`valid_to`.
- **Evidence that THIS project uses it:** `app/database/warehouse.sql:19-20, 40-41, 57`
  (validity columns), SCD writes in `app/database/etl_procedures.sql`
  (invoked from `app/database/etl.py:707, 755`); row counts 470 / 161 / 151 measured
  2026-12-14. **Important nuance:** the *live* `dim_product` / `dim_supplier` /
  `dim_warehouse` tables have **no** validity columns — SCD2 exists only in the `dim_*_scd`
  tables. See register row R-14 (Partially verified).
- **Status:** external context only.

## N4. Materialised views — *external context only*

- **Source:** PostgreSQL documentation, "CREATE MATERIALIZED VIEW" —
  https://www.postgresql.org/docs/current/sql-creatematerializedview.html
- **Claim supported (external):** a materialised view stores the query result on disk and
  must be refreshed (`REFRESH MATERIALIZED VIEW`) to stay current; it trades freshness for
  read speed.
- **Why it matters here:** the dashboard/reports read pre-aggregated fact tables instead
  of re-aggregating raw movements on every page load.
- **Evidence that THIS project uses it:** *not verified as materialised views.* What exists
  is a **star schema of plain tables** (`fact_movement_daily`, `fact_inventory_daily`,
  `dim_*`) populated by the ETL — `app/database/schema.sql:223-281` and row counts
  measured 2026-12-14. No `CREATE MATERIALIZED VIEW` statement was found in the repo.
  See register row R-15 (Unverified as stated / reframe as "pre-aggregated fact tables").
- **Status:** external context only.

## N5. Chart.js vs Plotly — *external context only*

- **Source:** Chart.js docs — https://www.chartjs.org/docs/latest/ ; Plotly.js docs —
  https://plotly.com/javascript/
- **Claims supported (external):**
  - Chart.js is a canvas-based 2D charting library, small bundle, good for bar/line/doughnut.
  - Plotly.js is a much larger scientific-visualisation library that ships 3D surfaces
    (`surface3d`), WebGL traces and is typically several megabytes uncompressed.
- **Why it matters here:** the project loads Chart.js on every page but Plotly only where a
  3D EOQ sensitivity surface is needed — a deliberate bundle-size decision.
- **Evidence that THIS project does this:** `app/templates/base.html` (vendored
  `chart.umd` + `chartjs-plugin-datalabels` + GSAP/ScrollTrigger, no Plotly),
  `app/templates/dashboard.html:5` and `app/templates/eoq_calculator.html:5` are the only
  templates loading the vendored `js/vendor/plotly-2.27.0.min.js`; file sizes measured
  locally (plotly ≫ chart.umd). See register rows R-30, R-31.
- **Status:** external context only.

## N6. Content-Security-Policy nonces — *external context only*

- **Source:** MDN Web Docs, "Content-Security-Policy / nonce" —
  https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Content-Security-Policy/nonce
- **Claim supported (external):** a per-request random `nonce` lets the browser execute
  only the inline scripts that carry that nonce, defeating injected `<script>` tags while
  still allowing first-party inline code.
- **Why it matters here:** the app generates a fresh nonce per request and injects it into
  `script-src`.
- **Evidence that THIS project does it:** `app/security/headers.py:19`
  (`g.csp_nonce = secrets.token_urlsafe(24)`) and `:41`
  (`script-src 'self' {nonce_src}`); nonce consumed by templates.
  See register row R-40.
- **Status:** external context only.

## N7. Rate limiting — *external context only*

- **Source:** Flask-Limiter documentation — https://flask-limiter.readthedocs.io/
- **Claim supported (external):** Flask-Limiter throttles requests per remote address or
  per key with `@limiter.limit("N per minute")`, returning HTTP 429 when exceeded.
- **Why it matters here:** auth and write endpoints are throttled; the app ships a 429 error page.
- **Evidence that THIS project does it:** `app/routes/auth.py:17` (login 10/min),
  `:61` (register 5/min), `:82` (5/hour), `app/routes/api.py` writes 30/min and
  movements 60/min (`api.py:293, 314, 378, 568, 586`); error template
  `app/templates/errors/429.html`. See register rows R-41, R-42.
- **Status:** external context only.

## N8. Star schema / ETL — *external context only*

- **Source:** general data-warehouse practice (Kimball): fact tables hold additive
  measures, dimension tables hold descriptive attributes; ETL loads them on a schedule.
- **Claim supported (external):** pre-building `fact_movement_daily` lets a dashboard sum
  a day of movements with one indexed scan instead of scanning every raw movement row.
- **Evidence that THIS project does it:** `app/database/schema.sql:223-281`,
  `app/database/etl.py`, `migrate.py:128 run_etl()`,
  `fact_movement_daily` = 24,081 rows / `fact_inventory_daily` = 3,000 rows
  (measured 2026-12-14). See register rows R-16…R-18.
- **Status:** external context only.

---

### Sources not used / not consulted
No source was needed for project-specific facts (numbers, features, tests) — all of those
come from the repository, the live database, the pytest output and the screenshots, and are
registered in `../evidence-register.md`.
