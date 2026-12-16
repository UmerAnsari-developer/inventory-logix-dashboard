# Task Ledger — Remove Reporting Workflow Feature

## Goal
Completely remove the "Reporting" feature (Submit Report / My Team) from the application.

## Components to Remove
| Layer | Files/Items |
|-------|-------------|
| Routes | `app/routes/reports_workflow.py` (blueprint), `app/routes/__init__.py` import |
| Templates | `app/templates/reports_workflow/` (team.html, submit.html, detail.html) |
| Service | `app/services/report_service.py` |
| App factory | `app/__init__.py` import + `register_blueprint` |
| Navigation | `app/templates/base.html` lines 165, 170 (Reporting menu items) |
| Database schema | `reports` table, `reporting_manager_id` column on `users`, indexes |
| Database MV | `app/database/reports_mv.sql`, references in `connection.py`, `etl.py` |
| Seed data | Reporting manager hierarchy setup in `seed.py` |
| Tests | `tests/test_report_workflow.py`, `tests/test_reports_fact.py`, `tests/test_async_reports_progress.py` |

## Workstreams
| # | Owner | Files | Acceptance |
|---|-------|-------|------------|
| R1 | backend-lead | routes, service, app factory, DB schema, seed, etl | Routes gone, blueprint unregistered, DB clean, tests updated |
| R2 | frontend-lead | templates, base.html nav | No reporting templates, nav links gone |
| R3 | tester | tests removal + full suite | All tests pass, no import errors |

## Dependencies
- R1 and R2 can run in parallel (disjoint files)
- R3 after R1+R2

## Constraints
- No commits until verified
- Keep `audit_report_service.py` and `scheduled_audit_reports` table (different feature)
- Keep `warehouse.sql` audit references
- Tests run against `inventory_db_test` only

## Verification
- `pytest tests/ -q` → green
- App starts, no import errors
- Navigation renders without Reporting menu
- All remaining features work (admin, inventory, PO, dashboard, etc.)