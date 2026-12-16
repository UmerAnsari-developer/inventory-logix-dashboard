# InventoryLogix Technology Stack

**Verified:** 2026-12-14 against `fb921bc` plus the existing working tree.

## 1. Runtime and application stack

| Layer | Technology / version evidence | Role in project | Evidence |
|---|---|---|---|
| Language | Python 3.14.5 in the project virtual environment | Backend language | Intake environment verification; `run.py:1-92` |
| Web framework | Flask `>=3.0` | Routing, templates, request lifecycle, extensions | `requirements.txt:1` |
| Application pattern | Flask application factory | Environment-specific config and blueprint composition | `app/__init__.py:46-49,286-302` |
| Authentication | Flask-Login `>=0.6` | Session identity and login enforcement | `requirements.txt:6`; `app/__init__.py:247-280` |
| Forms / CSRF | Flask-WTF `>=1.2` | CSRF-enabled form handling | `requirements.txt:7`; `app/config/settings.py:56-57` |
| Rate limiting | Flask-Limiter `>=3.5` | Route request limits | `requirements.txt:8`; `app/routes/auth.py:16-17,60-61` |
| Response compression | Flask-Compress `>=1.14` | Gzip response compression | `requirements.txt:3`; `app/__init__.py:66-67` |
| Migrations | Flask-Migrate `>=4.0`; Alembic config | Versioned raw-SQL migrations | `requirements.txt:2`; `alembic.ini:1-11`; `migrations/versions/*` |
| Database driver | psycopg2-binary `>=2.9` | PostgreSQL connectivity and parameterized SQL | `requirements.txt:4` |
| Database | PostgreSQL | Operational store, procedures, triggers, warehouse, job queue | `app/database/schema.sql`; `app/database/warehouse.sql` |
| Configuration | python-dotenv `>=1.0` | Environment configuration | `requirements.txt:5`; `app/__init__.py:10-12` |
| Email | SendGrid `>=6.0` plus SMTP settings | Password reset and optional alert email | `requirements.txt:12`; `app/services/mailer.py:35-220`; `app/config/settings.py:72-83` |
| HTTP client | requests `>=2.31` | Slack/webhook alert delivery | `requirements.txt:10`; `app/services/alert_notifier.py:52-63` |
| Data processing | pandas `>=2.0` | Available for dataset/seed processing | `requirements.txt:15`; `app/services/dataset_service.py` |
| Process metrics | psutil `>=5.9` | Monitoring/health helpers | `requirements.txt:16`; `app/services/admin_dashboard_service.py` |
| WSGI server | Gunicorn `>=21.2` | Production server | `requirements.txt:13`; `run.py:41-80`; `render.yaml:30` |
| Encryption support | cryptography `>=41.0` | Backup encryption | `requirements.txt:14`; `app/services/backup_service.py`; `tests/test_backup_encryption.py` |

`requirements.txt` uses lower bounds rather than exact pins. Do not present it as a fully reproducible lockfile.

## 2. Frontend stack

| Technology | Verified version | Delivery / use | Evidence |
|---|---:|---|---|
| Jinja2 templates | Flask bundled | 55 current HTML templates; server-rendered pages | `app/templates/`; `app/__init__.py:49-54` |
| Vanilla JavaScript | repository-local, unbundled | Interactions, AJAX, theme, animations, charts | `app/static/js/`; no application build configuration |
| CSS | repository-local | Main, landing, and intelligence styling | `app/static/css/style.css`, `landing.css`, `ai-features.css` |
| Chart.js | 4.4.0 | Global charts and datalabels | `app/static/js/vendor/chart.umd.min.js:8`; `app/templates/base.html:47-49` |
| chartjs-plugin-datalabels | 2.2.0 | Chart labels | `app/static/js/vendor/chartjs-plugin-datalabels.min.js:2` |
| Plotly | 2.27.0 | Dashboard and EOQ surfaces | `app/static/js/vendor/plotly-2.27.0.min.js`; `app/templates/dashboard.html:5`; `app/templates/eoq_calculator.html:5` |
| GSAP | 3.15.0 | Entrance/page animations | `app/static/js/vendor/gsap.min.js:2`; `app/templates/base.html:50` |
| ScrollTrigger | 3.15.0 | Scroll-linked animation | `app/static/js/vendor/ScrollTrigger.min.js:2`; `app/templates/base.html:51` |
| Three.js | revision 160 | Public/auth 3D background | `app/static/js/vendor/three.module.js:6`; `app/templates/base.html:14`; `app/static/js/auth-bg.js` |

There is no React, Vue, Angular, Next.js, Vite, Webpack, or other SPA/build-tool stack in the application. The root `package.json` contains only the `ecc-universal` development dependency and is not an application frontend build.

## 3. Testing and QA stack

| Tool | Evidence | Use |
|---|---|---|
| pytest | `pytest.ini:1-4`; 84 `tests/test_*.py` files | Unit, service, route, database, security, ETL, and integration tests |
| Playwright Python | `tests/conftest.py:9`; browser-oriented fixtures at `tests/conftest.py:154-160` | Browser UI flows and screenshots |
| Flask test client | `tests/conftest.py:92-99` | HTTP-level route testing |
| PostgreSQL test database | `tests/conftest.py:42-81` | Isolated integration database, name must end in `_test` |

Best recorded full-suite result: **848 collected; 846 passed, 1 failed, 1 skipped, 5 warnings in 546.89 s** (`presentation-workspace/04-evidence/research/pytest-run-2.txt`). This is not an all-green result.

## 4. Deployment and operations

| Area | Implementation | Evidence |
|---|---|---|
| Local development | Werkzeug server via `python run.py`, default port 5000 | `run.py:83-92` |
| Production | Gunicorn, one worker, two threads, 120 s timeout | `run.py:41-80`; `render.yaml:30` |
| Hosting configuration | Render Blueprint with managed PostgreSQL, environment wiring, and `/api/health` check | `render.yaml:18-49` |
| Compression | Flask-Compress on every app | `app/__init__.py:66-67` |
| Logging | Console plus persistent `inventorylogix.log`; slow requests over 1 s are logged | `app/__init__.py:69-79,153-159` |
| Caching | In-process TTL/LRU caches; no Redis | `app/utils/cache.py:1-10,23-242` |
| Rate-limit store | Flask-Limiter in-memory store; account lockout separately persisted in PostgreSQL | `app/config/settings.py:91-95`; `app/services/auth_service.py:24-29` |
| Background work | Daemon threads by default; optional PostgreSQL job queue/worker | `app/routes/ui.py:3038-3119`; `app/worker.py:1-151` |
| Health | `/api/health`; Render uses it as health check | `app/routes/api.py:35-49`; `render.yaml:31` |

No Docker image, Docker Compose file, Kubernetes manifest, or other container/orchestration configuration is present in the repository.

## 5. Safe stack summary for slides

**Recommended wording:** “InventoryLogix uses a Python 3.14 / Flask 3 application-factory architecture, PostgreSQL stored procedures and triggers, Jinja2 with vanilla JavaScript, Chart.js/Plotly for analytics, GSAP/Three.js for interaction and visual effects, pytest/Playwright for validation, and a single-worker Gunicorn/Render deployment profile.”

**Avoid:** “fully pinned stack,” “horizontally scalable,” “real-time streaming,” “AI/ML platform,” “microservices,” or “containerized deployment.” None is established by the repository.
