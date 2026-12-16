# InventoryLogix Database Analysis

**Verified:** 2026-12-14 against current source and a read-only live PostgreSQL query.

## 1. Database platform and access model

- PostgreSQL is the only application datastore; psycopg2 is the driver (`requirements.txt:4`).
- The schema is applied from SQL files and Alembic migrations. First-run bootstrap/seed behavior is initiated by `bootstrap_database()` in the app factory (`app/__init__.py:175-189`; `app/database/connection.py`).
- Repositories use parameterized SQL and predominantly call `sp_*` functions. Dynamic SQL is restricted to known filter fragments and bound values; for example, replenishment filters are assembled only from fixed clauses (`app/repositories/product_repo.py:153-190`).
- The application connects with UTC pinned by connection configuration (`app/config/settings.py:25-29`).

## 2. Operational schema

### 2.1 Core tables and relationships

| Table | Key fields | Relationships / role | Evidence |
|---|---|---|---|
| `users` | id PK; unique username/email; role; active flag; OAuth fields | Parent of movements, settings, sessions, audit, notifications, admin metadata | `app/database/schema.sql:6-32` |
| `suppliers` | id PK; name; location; lead days; spend; reliability | Parent of products and purchase orders; soft-deletable | `app/database/schema.sql:38-51` |
| `products` | id PK; SKU; warehouse; stock; reorder point; EOQ inputs; price; supplier FK; on_order | Central stock master; soft-deletable | `app/database/schema.sql:53-72` |
| `movements` | id PK; product FK; type; quantity; user FK | Append-style stock ledger with soft delete | `app/database/schema.sql:74-95` |
| `purchase_orders` | id PK; unique number; supplier/product FKs; quantity; cost; status; received quantity | Procurement state; soft-deletable | `app/database/schema.sql:136-164` |
| `goods_receipts` | id PK; PO/user FKs; quantity; idempotency key | Receipt history for partial/full PO receipt | `app/database/schema.sql:162-180` |
| `user_settings` | user FK; unique (user,key) | Per-user preferences/thresholds | `app/database/schema.sql:182-189` |
| `password_reset_tokens` | user FK; unique hash; expiry; used flag | Single-use reset tokens | `app/database/schema.sql:191-198` |
| `audit_log` | user FK; action; target; JSON detail; IP | Operational audit trail | `app/database/schema.sql:200-214` |
| `user_sessions` | user FK; unique session token; activity/logout | Live and historical sessions | `app/database/schema.sql:283-299` |
| `rate_limit_state` | unique key; count/window/expiry | PostgreSQL-backed account lockout state | `app/database/schema.sql:308-320` |
| `model_monitoring_alerts` | SKU/model/type/date/severity/status | Persisted and deduplicated system alerts | `app/database/schema.sql:326-347` |
| `notifications` | user FK; title/message/read/dedup key | User and admin notification center | `app/database/schema.sql:353-373` |
| `system_backups` | admin metadata, path/status/checksum/encryption fields | Application backup registry | `app/database/schema.sql:381-397` |
| `system_config_overrides` | unique key/value/sensitive/update metadata | Admin-controlled configuration overrides | `app/database/schema.sql:399-411` |
| `scheduled_audit_reports` | schedule/format/parameters/run timestamps | Scheduled audit report definitions | `app/database/schema.sql:413-431` |
| `idempotency_keys` | unique (key,user); JSON response | Safe write retries | `app/database/schema.sql:436-445` |
| `job_queue` | task/payload/status/attempts/lock/result/error | Optional persistent background work | `app/database/schema.sql:447-468` |

### 2.2 Relationship summary

```text
suppliers 1 ──── * products 1 ──── * movements
    │                 │
    │                 └──────── * purchase_orders 1 ──── * goods_receipts
    │
    └─────────────────────────── * purchase_orders

users 1 ──── * movements
  ├──── * user_settings
  ├──── * user_sessions
  ├──── * audit_log
  ├──── * notifications
  └──── * goods_receipts
```

Delete behavior is explicit: product supplier FK uses `ON DELETE SET NULL`; movement product/user and PO supplier/product/goods-receipt links use `ON DELETE RESTRICT`; settings/session links cascade (`app/database/schema.sql:38-180,283-299`).

## 3. Warehouse / star schema

### 3.1 Core star schema

| Table | Grain / key | Purpose | Evidence |
|---|---|---|---|
| `dim_date` | date PK | Calendar attributes | `app/database/schema.sql:223-233` |
| `dim_warehouse` | warehouse key PK | Warehouse code/name/city/region | `:235-241` |
| `dim_product` | product key PK; unique SKU | Product lookup and analytical attributes | `:243-250` |
| `dim_supplier` | supplier key PK | Supplier lookup and performance attributes | `:252-259` |
| `fact_movement_daily` | date × warehouse × product PK | Daily IN/OUT/net quantities and values | `:261-271` |
| `fact_inventory_daily` | date × warehouse × product PK | Daily stock, reorder point, inventory value | `:273-281` |

Live report SQL joins facts and product dimension with `fm.product_key = dp.product_key` (`app/routes/ui.py:1664-1665,1825-1826,1864-1865`). ETL maps operational products to the dimension by SKU (`app/database/etl.py:224-230,257-260`).

### 3.2 SCD Type 2 and audit facts

SCD2/history tables are defined separately in `app/database/warehouse.sql`:

- `dim_product_scd` (`:9-29`);
- `dim_supplier_scd` (`:32-47`);
- `dim_warehouse_scd` (`:51-64`);
- `dim_user` has the same validity/hash pattern (`:68-83`).

The SCD merge functions close prior rows with `valid_to = NOW()` and `is_current = FALSE`, then insert a changed version with `valid_from`, current flag, and row hash (`app/database/etl_procedures.sql:9-192`).

Additional facts:

- `fact_login_events` (`app/database/warehouse.sql:88-102`);
- `fact_session_activity` (`:107-130`);
- `fact_signup_events` (`:132-147`);
- `fact_audit_daily` (`:149-158`).

### 3.3 Critical wording correction

Do not say “the live `dim_product` and `dim_supplier` are SCD2.” Those tables do not have validity columns. Say “the warehouse maintains SCD2 history in `dim_product_scd`, `dim_supplier_scd`, and `dim_warehouse_scd`; `dim_user` also carries validity fields.”

## 4. Stored procedures/functions

Current source inventory across `app/database/*.sql`:

- **129** `CREATE FUNCTION` definitions;
- **121** unique function names;
- **92** unique `sp_*` names;
- `app/database/procedures.sql` contributes 90 definitions / 82 unique names.

The count is a lower-bound claim, not a count of distinct business capabilities. Use **84+ stored procedures** in presentation-safe wording.

Representative groups:

| Area | Functions | Evidence |
|---|---|---|
| Products | list/find/create/update/delete/set stock/set on-order/categories/warehouses/low stock | `app/database/procedures.sql:8-158` |
| Suppliers | list/find/create/update/delete | `:160-225` |
| Movements | record/history/daily totals/daily in-out/product daily/count/list/export/soft delete | `:227-355,893-899,1316-1452` |
| Users/auth | create/find/list/active/role/password/OAuth helpers/reset tokens/sessions | `:356-562`; `app/database/auth_login.sql` |
| Audit/settings | record/recent/count/settings all/set many/upsert batch | `:564-628,815+` |
| POs / receipts | list/count/create/transition/goods receipt create/list | `:629-810,1454-1510` |
| Administration | backups/config overrides/scheduled reports | `:992-1110` |
| Idempotency | check/reserve/record/cleanup | `:1111-1158` |
| Retention | audit/session/idempotency/rate-limit purge and run-all | `:1166-1230` |
| Monitoring | active sessions/login/signup/user summary/daily logins | `app/database/etl_procedures.sql:471-610` |

### 4.1 Current procedure names

Use:

- `sp_movement_record` — `app/database/procedures.sql:227`;
- `sp_po_transition` — `:700`;
- `sp_po_create` — `:664`;
- `sp_product_list` — `:8`.

Older documentation references such as `sp_movement_create` and `sp_po_update_status` are stale.

## 5. Triggers and constraints

### 5.1 Current trigger inventory

`app/database/triggers.sql` contains **10 core triggers** and 10 trigger functions:

1. `trg_user_signup`;
2. `trg_session_create`;
3. `trg_session_end`;
4. `trg_session_cleanup`;
5. `trg_product_audit`;
6. `trg_supplier_audit`;
7. `trg_validate_movement`;
8. `trg_movement_stock_update`;
9. `trg_movement_soft_delete`;
10. `trg_po_audit`.

Evidence: `app/database/triggers.sql:62-368`. The helper `current_app_user_id()` resolves actor attribution through PostgreSQL session settings.

The movement validator rejects invalid product IDs and prevents negative stock (`app/database/triggers.sql:243-270`). Product, supplier, movement, and PO audit triggers write `audit_log` rows (`:177-238,275-333,338-368`).

### 5.2 Constraints

- movement type is IN/OUT/ADJUSTMENT/RETURN and quantity is positive (`app/database/schema.sql:74-84,567-574`);
- PO status and quantity/cost are constrained (`:136-150`);
- goods receipt quantity is positive and idempotency key is unique when supplied (`:165-180`);
- products use a partial unique live-SKU index to permit reuse of a soft-deleted SKU (`:109-134`);
- product/supplier non-negative and range constraints are added idempotently (`:503-565`).

## 6. ETL model

### 6.1 Operational → analytical flow

1. Build warehouse, product, and supplier dimensions from operational tables (`app/database/etl.py:133-230`).
2. Aggregate movement facts by day/warehouse/product and quantity/value (`:233-268`).
3. Reconstruct inventory facts with a backward window-function stock walk and clamp negative reconstructed stock to zero (`:271-354`).
4. Advance the high-water mark only after the relevant stage commits (`:507-592`).
5. Full rebuild truncates analytical tables and reconstructs history (`:600-620`).
6. A session advisory lock prevents concurrent runs (`:489-502`).

### 6.2 Accuracy caveats

- Historical movement facts built before soft-delete support may retain deleted-movement contributions unless a full rebuild is run (`app/database/etl.py:239-242`).
- The backward inventory walk deliberately does not filter soft-deleted movement deltas so it stays consistent with `products.current_stock`, which also retains those deltas (`app/database/etl.py:293-304`).
- The 30-day inventory fact horizon is a configured constant (`app/database/etl.py:32`).

## 7. RLS and security-related database behavior

The schema enables RLS on every public table while defining no policies (`app/database/schema.sql:475-497`). The intended effect is deny-by-default for roles that do not own/bypass the table; the Flask application connects as the table owner and therefore bypasses RLS (`app/database/schema.sql:476-483`). This is a database hardening measure for exposed projects, not tenant isolation.

## 8. Dated live database snapshot

Read-only query date: **2026-12-14**.

| Query | Result |
|---|---:|
| Active products | 101 |
| Active suppliers | 36 |
| Active movements | 24,426 |
| Active POs | 89 |
| Goods receipts | 38 |
| `warehouses` master rows | 13 |
| `dim_warehouse` rows | 10 |
| Assigned product warehouses | 10 |
| Strictly below ROP | 21 |
| Actionable below ROP | 20 |
| `fact_movement_daily` | 24,081 |
| `fact_inventory_daily` | 3,000 |
| `dim_product_scd` | 470 |
| `dim_supplier_scd` | 161 |
| `dim_warehouse_scd` | 151 |
| Movement min date | 2024-01-01 |
| Movement max date | 2026-12-14 |
| Active OUT movement value | ₹23,139,686.08 |

Interpretation rules:

- These values are mutable. Label them “live database snapshot, 2026-12-14.”
- Earlier screenshots show 100 products, 24,425 movements, and 88 POs because they were captured before later seed/state changes.
- “10 warehouses” means 10 active/assigned warehouse locations or dimension rows; the operational master table has 13 rows.
- Below-ROP must state the predicate. Strictly below is 21; actionable (`stock <= ROP` and `on_order <= 0`) is 20. The earlier screenshot displayed 19 at its capture time.

## 9. Database risks

1. Audit-integrity route unpacks a `RealDictRow` as a tuple (`app/routes/admin/audit_report_routes.py:336-339`), so its returned counts are likely incorrect.
2. The health failure branch references an undefined `LOGGER` (`app/routes/api.py:48`); healthy path is verified.
3. Older auto-draft paths update `on_order` for a draft PO even though the PO contract begins at approval (`app/routes/ui.py:573,618`; `app/database/procedures.sql:675-699`).
4. `audit_log.target_id` is polymorphic and has no FK; hard-deleted targets can leave a dangling identifier (documented accepted tradeoff in `README.md:219-220`).
5. The data warehouse and operational schema share a database, so deployment/backup isolation is not demonstrated.
6. Alembic is installed and migration files exist, but a current production migration upgrade was not executed in this analysis.
7. Live data is mutable and seeded; there is no immutable benchmark dataset in the repository for all claims.
