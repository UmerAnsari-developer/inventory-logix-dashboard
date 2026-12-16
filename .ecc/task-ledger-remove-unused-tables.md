# Task Ledger — Remove Unused Tables

## Goal
Drop 4 unused tables from schema.sql and fix the one reference to `warehouses` table.

## Tables to Remove (from schema.sql)
1. `roles` (lines 36-66, plus seed INSERT lines 45-57)
2. `job_role_permissions` (lines 62-66)
3. `warehouses` (lines 410-415, plus indexes)
4. `goods_receipts` (lines 195-210, plus indexes)

## Query to Fix
- `app/routes/ui.py` line 2782: `SELECT COUNT(*) AS c FROM warehouses` → `SELECT COUNT(DISTINCT warehouse) AS c FROM products WHERE warehouse IS NOT NULL`

## Workstreams
| # | Owner | Files | Acceptance |
|---|-------|-------|------------|
| B | backend-lead | app/database/schema.sql, app/routes/ui.py | Tables dropped, query fixed, tests pass |

## Verification
- `pytest tests/ -q` → green
- App starts, no import errors
- Landing page stat still renders