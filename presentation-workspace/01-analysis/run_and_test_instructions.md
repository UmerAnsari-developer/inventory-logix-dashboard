# InventoryLogix Run and Test Instructions

**Verified:** 2026-12-14 against `fb921bc` plus the existing working tree  
**Purpose:** reproducible local startup, data-pipeline, health-check, and test commands for evidence capture

> These commands are for a local development database and a separate local `*_test` database. They are not authorization to run destructive operations against a shared, production, or cloud database.

## 1. Safety boundaries

1. **Never expose `.env`.** Copy `.env.example` to `.env`, keep the file untracked, and never paste its contents, database password, secret key, SMTP credentials, webhook URL, or API key into logs, slides, screenshots, or evidence files.
2. **Use a separate test database.** `tests/conftest.py:42-81` forces `localhost`, clears `DATABASE_URL`, and refuses any test database whose name does not end in `_test`. It is still a guard, not permission to point at a shared database that happens to share the suffix.
3. **Do not run concurrent pytest sessions.** ETL tests use PostgreSQL advisory lock `774001`; a competing run can return `skipped: True` and cause order-dependent failures. Residual rows can also affect later assertions.
4. **First start mutates the configured development database.** A fresh database receives schema, procedures, warehouse objects, triggers, seed data, and ETL (`app/database/connection.py:466-494,549-574`). An existing database receives a smaller auth/optimization/ETL-procedure repair pass.
5. **ETL and migrations mutate data.** Run them only against a local development or disposable database. Do not run a destructive restore on the live development database merely to produce presentation evidence.
6. **Use local seeded accounts for browser verification.** Enter credentials interactively or through an uncommitted local test harness; do not copy them into deck copy or committed capture scripts.

## 2. Verified local environment

| Check | Verified result | Evidence / command |
|---|---|---|
| Python | 3.14.5 | `.\myvenv\Scripts\python.exe --version` |
| pip | 26.1.1 | `.\myvenv\Scripts\python.exe -m pip --version` |
| pytest | 9.1.1 | `.\myvenv\Scripts\python.exe -m pytest --version` |
| PostgreSQL client | 18.4 | `psql --version` |
| Application import | `import-ok` | `.\myvenv\Scripts\python.exe -c "import app; print('import-ok')"` |
| Flask test discovery | `tests` is the configured test path | `pytest.ini:1-4` |
| Test database guard | local host, empty `DATABASE_URL`, suffix `_test` | `tests/conftest.py:27-81` |

`requirements.txt` contains runtime dependencies but not pytest or Playwright. Install those test-only tools separately.

## 3. One-time setup

Run PowerShell from the repository root.

```powershell
python -m venv myvenv
.\myvenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install pytest playwright
python -m playwright install chromium
```

If PowerShell blocks activation, invoke the virtual environment directly in every command:

```powershell
.\myvenv\Scripts\python.exe -m pip install -r requirements.txt
.\myvenv\Scripts\python.exe -m pip install pytest playwright
.\myvenv\Scripts\python.exe -m playwright install chromium
```

Create local configuration without displaying it:

```powershell
Copy-Item .env.example .env
notepad .env
```

Set at least:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=inventory_db
DB_USER=postgres
DB_PASSWORD=<local PostgreSQL password>
SECRET_KEY=<long random local secret>
FLASK_ENV=development
```

Do not paste the real values into this document. `RUN_ETL_ON_STARTUP` defaults to `true`; after the initial warehouse build, it may be set to `false` to avoid an unnecessary startup ETL (`app/config/settings.py:102-105`).

## 4. Create the local databases

Use the PostgreSQL tools installed with the local server. These commands may prompt for the local PostgreSQL password:

```powershell
createdb -h localhost -U postgres inventory_db
createdb -h localhost -U postgres inventory_db_test
```

Verify names without printing credentials:

```powershell
psql -h localhost -U postgres -d postgres -tAc "SELECT datname FROM pg_database WHERE datname IN ('inventory_db','inventory_db_test') ORDER BY 1;"
```

If the shell hangs at a password prompt, enter the local password interactively or configure the approved local PostgreSQL client authentication method. Do not place the password in the command line, command history, or evidence file.

## 5. Start the application

```powershell
.\myvenv\Scripts\python.exe run.py
```

Expected local URL: `http://localhost:5000`. `run.py` uses Werkzeug debug mode for local development and Gunicorn only in the non-debug/production path (`run.py:41-92`).

Check liveness from a second terminal:

```powershell
$response = Invoke-WebRequest -Uri 'http://localhost:5000/api/health' -UseBasicParsing -TimeoutSec 10
$response.StatusCode
$response.Content
```

A healthy response is HTTP `200` with `success: true`, `status: healthy`, and `database: connected`. The healthy path was verified on 2026-12-14 and is retained in the project analysis. A final health probe during artifact writing timed out while an existing listener was present; that transient result does **not** invalidate the earlier successful HTTP evidence, but it means a fresh health check is required before capturing new runtime screenshots.

Stop the server with `Ctrl+C` in its terminal.

## 6. Run or refresh the analytical warehouse

ETL mutates the analytical tables and can take materially longer than a normal request:

```powershell
.\myvenv\Scripts\python.exe migrate.py etl
```

The command invokes `etl_database()` through the application context (`migrate.py:128-146`). The pipeline builds dimensions and daily facts, advances a movement high-water mark, and uses a PostgreSQL advisory lock to skip a concurrent run (`app/database/etl.py:474-620`).

The same ETL can be triggered by a write-role user from `/monitoring`; the route is non-blocking by default (`app/routes/ui.py:3012-3119`).

### Optional persistent worker

Set `JOB_QUEUE_ENABLED=1` in `.env`, then use **one** execution mode:

```powershell
# In-process worker starts with the application; do not also run the standalone worker.
.\myvenv\Scripts\python.exe run.py

# OR disable the in-process execution path and run a standalone worker.
.\myvenv\Scripts\python.exe -m app.worker
```

The queue is opt-in and disabled by default (`app/config/settings.py:110-114`; `app/worker.py:1-151`).

## 7. Inspect Alembic migration state

```powershell
.\myvenv\Scripts\python.exe migrate.py current
.\myvenv\Scripts\python.exe migrate.py history
```

To apply pending migrations, use a local development or disposable database:

```powershell
.\myvenv\Scripts\python.exe migrate.py upgrade
```

The helper delegates to `alembic upgrade head` (`migrate.py:60-75`). This analysis did **not** execute a production migration upgrade. Note that runtime bootstrap applies SQL files directly; Alembic state and runtime SQL bootstrap are related but not demonstrated to be equivalent.

## 8. Test database and suite

### 8.1 Confirm isolation before pytest

The suite must resolve to a local database whose name ends in `_test`; `inventory_db_test` is the default. The checks are in `tests/conftest.py:27-81`.

```powershell
$env:TEST_DB_NAME = 'inventory_db_test'
.\myvenv\Scripts\python.exe -m pytest --collect-only -q
```

Before a full run, ensure no other pytest process is active and use a fresh or intentionally reset dedicated test database. The analysis did not obtain a clean current-tree rerun because another pytest process remained active and residual test-database state affected later attempts.

### 8.2 Full suite and retained evidence

```powershell
.\myvenv\Scripts\python.exe -m pytest -q --tb=short
```

To retain a text artifact:

```powershell
.\myvenv\Scripts\python.exe -m pytest -q --tb=short 2>&1 |
  Tee-Object -FilePath 'presentation-workspace/04-evidence/research/pytest-current.txt'
$pytestExitCode = $LASTEXITCODE
```

For a machine-readable result:

```powershell
.\myvenv\Scripts\python.exe -m pytest -q --junitxml='presentation-workspace/04-evidence/research/pytest-current.xml'
```

### 8.3 Focused verification

Examples:

```powershell
# Authentication and RBAC
.\myvenv\Scripts\python.exe -m pytest tests/test_auth.py tests/test_roles.py tests/test_rbac_hierarchy.py -q

# API contract and security headers
.\myvenv\Scripts\python.exe -m pytest tests/test_api.py tests/test_security.py tests/test_openapi_contract.py -q

# ETL and warehouse behavior
.\myvenv\Scripts\python.exe -m pytest tests/test_etl.py -q

# Browser-oriented checks (requires Chromium)
.\myvenv\Scripts\python.exe -m pytest tests/test_frontend_mitigations.py -q
```

Use only filenames present in the current checkout; several files are modified or deleted in the pre-existing working tree.

### 8.4 Best recorded result and interpretation

The best retained full-suite artifact is `presentation-workspace/04-evidence/research/pytest-run-2.txt`:

```text
1 failed, 846 passed, 1 skipped, 5 warnings in 546.89s (0:09:06)
```

- **Collected:** 848 tests.
- **Failed:** `tests/test_batch3_phase3.py:92`, `test_verify_integrity_reports_intact_chain`; expected `broken_links == 0`, observed `1`.
- **Skipped:** `tests/test_po_receive_p0.py:352`, because the test database already contained goods receipts from other tests.

Present this as the **best recorded run**, not as a fresh all-green run. Do not use the stale “847 passed / 1 skipped” claim.

## 9. Capture safe live evidence

### 9.1 Anonymous health evidence

```powershell
$stamp = (Get-Date).ToUniversalTime().ToString('o')
$response = Invoke-WebRequest -Uri 'http://localhost:5000/api/health' -UseBasicParsing -TimeoutSec 10
"captured_at=$stamp" | Set-Content 'presentation-workspace/04-evidence/research/health-current.txt'
$response.StatusCode | Add-Content 'presentation-workspace/04-evidence/research/health-current.txt'
$response.Content | Add-Content 'presentation-workspace/04-evidence/research/health-current.txt'
```

### 9.2 Browser evidence

1. Open the target route in a browser at a recorded viewport.
2. Log in with a local seeded account without recording the credential in a committed script.
3. Capture the route URL, UTC timestamp, viewport, theme, and role—not the credential.
4. Prefer read-only GET routes. Do not use restore, delete, backup-overwrite, or other destructive controls merely for a screenshot.
5. Label every displayed count as capture-time data.

Existing genuine captures are indexed in `presentation-workspace/04-evidence/screenshot-inventory.md`. Do not use `04-inventory-detail.png` as a product-detail image: the requested ID was absent and the capture shows the inventory ledger plus a not-found toast.

## 10. Verification checklist

| Check | Pass condition | Evidence location |
|---|---|---|
| Import | `import-ok` | command output |
| Database | health reports `database: connected` | HTTP artifact |
| Route | expected page renders for the required role | screenshot + route manifest |
| ETL | pipeline returns success and monitoring shows a completed state | command output + `/monitoring` |
| Test isolation | resolved DB is local and ends in `_test` | `tests/conftest.py` guard + collection output |
| Test result | exact collected/pass/fail/skip summary retained | pytest text/JUnit artifact |
| Screenshot provenance | route, UTC timestamp, role, theme, and viewport recorded | evidence manifest |
| Secret hygiene | no `.env`, password, key, token, webhook, or reset token in artifacts | manual grep/review |

## 11. Known verification blockers

- A clean, isolated current-tree full pytest rerun was not obtained; the retained result contains one audit-chain failure and the later attempts encountered ETL lock contention and/or residual test data.
- The PostgreSQL client is installed, but an automated non-interactive `psql` probe timed out waiting for authentication in this shell. Use interactive local authentication rather than embedding credentials.
- During final artifact writing, an existing process was listening on port 5000 but a fresh `/api/health` request timed out. The earlier verified HTTP 200 response remains valid dated evidence; obtain a new health response before presenting newly captured runtime behavior.
- The application repository contains broad pre-existing working-tree modifications and deletions. Do not reset, clean, or attribute them to this analysis.
