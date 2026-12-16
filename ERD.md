# InventoryLogix Database ERD

## Complete Entity Relationship Diagram

```mermaid
erDiagram
    %% ============================================================
    %% CORE OPERATIONAL SCHEMA
    %% ============================================================

    USERS ||--o{ ROLES : "job_role"
    USERS ||--o{ USER_SETTINGS : "user_id"
    USERS ||--o{ PASSWORD_RESET_TOKENS : "user_id"
    USERS ||--o{ USER_SESSIONS : "user_id"
    USERS ||--o{ MOVEMENTS : "user_id"
    USERS ||--o{ GOODS_RECEIPTS : "received_by"
    USERS ||--o{ AUDIT_LOG : "user_id"
    USERS ||--o{ NOTIFICATIONS : "user_id"
    USERS ||--o{ SYSTEM_BACKUPS : "created_by"
    USERS ||--o{ SYSTEM_CONFIG_OVERRIDES : "updated_by"
    USERS ||--o{ SCHEDULED_AUDIT_REPORTS : "created_by"
    USERS ||--o{ SCHEDULED_AUDIT_REPORTS : "updated_by"
    USERS ||--o{ IDEMPOTENCY_KEYS : "user_id"

    ROLES ||--o{ JOB_ROLE_PERMISSIONS : "job_role"

    SUPPLIERS ||--o{ PRODUCTS : "supplier_id"
    SUPPLIERS ||--o{ PURCHASE_ORDERS : "supplier_id"

    PRODUCTS ||--o{ MOVEMENTS : "product_id"
    PRODUCTS ||--o{ PURCHASE_ORDERS : "product_id"

    PURCHASE_ORDERS ||--o{ GOODS_RECEIPTS : "po_id"

    %% ============================================================
    %% DATA WAREHOUSE - STAR SCHEMA
    %% ============================================================

    DIM_DATE ||--o{ FACT_MOVEMENT_DAILY : "date_key"
    DIM_DATE ||--o{ FACT_INVENTORY_DAILY : "date_key"
    DIM_DATE ||--o{ FACT_AUDIT_DAILY : "date_key"

    DIM_WAREHOUSE ||--o{ FACT_MOVEMENT_DAILY : "warehouse_key"
    DIM_WAREHOUSE ||--o{ FACT_INVENTORY_DAILY : "warehouse_key"

    DIM_PRODUCT ||--o{ FACT_MOVEMENT_DAILY : "product_key"
    DIM_PRODUCT ||--o{ FACT_INVENTORY_DAILY : "product_key"

    DIM_SUPPLIER ||--o{ FACT_MOVEMENT_DAILY : "supplier_key"
    DIM_SUPPLIER ||--o{ FACT_INVENTORY_DAILY : "supplier_key"

    DIM_USER ||--o{ FACT_LOGIN_EVENTS : "user_key"
    DIM_USER ||--o{ FACT_SESSION_ACTIVITY : "user_key"
    DIM_USER ||--o{ FACT_SIGNUP_EVENTS : "user_key"
    DIM_USER ||--o{ FACT_AUDIT_DAILY : "user_key"

    %% ============================================================
    %% ETL SOURCE RELATIONSHIPS (logical)
    %% ============================================================

    PRODUCTS ..> DIM_PRODUCT : "ETL source"
    SUPPLIERS ..> DIM_SUPPLIER : "ETL source"
    WAREHOUSES ..> DIM_WAREHOUSE : "ETL source"
    MOVEMENTS ..> FACT_MOVEMENT_DAILY : "ETL aggregate"
    PRODUCTS ..> FACT_INVENTORY_DAILY : "ETL snapshot"
    USERS ..> DIM_USER : "ETL source"
    USER_SESSIONS ..> FACT_SESSION_ACTIVITY : "ETL source"
    AUDIT_LOG ..> FACT_AUDIT_DAILY : "ETL aggregate"

    %% ============================================================
    %% TABLE DEFINITIONS
    %% ============================================================

    USERS {
        serial id PK
        varchar(60) username UK
        varchar(150) email UK
        varchar(256) password_hash
        varchar(20) role "admin/manager/viewer"
        boolean is_active
        timestamp last_login
        timestamp created_at
        varchar(20) oauth_provider
        varchar(200) oauth_id
        varchar(150) full_name
        varchar(40) department
        varchar(40) job_role FK
        timestamp deleted_at
    }

    ROLES {
        varchar(40) job_role PK
        varchar(80) label
        varchar(40) department
        text description
        integer sort_order
    }

    JOB_ROLE_PERMISSIONS {
        varchar(40) job_role PK,FK
        varchar(60) permission PK
    }

    SUPPLIERS {
        serial id PK
        varchar(150) name "UK (live)"
        varchar(10) initials
        varchar(200) location
        integer lead_days
        numeric(12,2) spend_amount
        numeric(5,2) reliability
        varchar(20) tone
        timestamp created_at
        timestamp deleted_at
    }

    PRODUCTS {
        serial id PK
        varchar(50) sku "UK (live)"
        varchar(150) name
        varchar(80) category
        varchar(80) warehouse
        integer current_stock
        integer reorder_point
        numeric(12,2) demand_rate
        numeric(12,2) ordering_cost
        numeric(12,2) holding_cost
        numeric(12,2) unit_price
        integer supplier_id FK
        integer on_order
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    MOVEMENTS {
        serial id PK
        integer product_id FK
        varchar(20) type "IN/OUT/ADJ/RETURN"
        integer quantity
        varchar(100) reference
        text notes
        integer user_id FK
        timestamp created_at
        timestamp deleted_at
    }

    PURCHASE_ORDERS {
        serial id PK
        varchar(40) po_number UK
        integer supplier_id FK
        integer product_id FK
        integer quantity
        numeric(12,2) unit_cost
        varchar(20) status "draft/approved/in_transit/received/cancelled"
        date eta_date
        timestamp created_at
        timestamp updated_at
        integer received_quantity
        timestamp deleted_at
    }

    GOODS_RECEIPTS {
        bigserial id PK
        integer po_id FK
        integer quantity
        integer received_by FK
        timestamp received_at
        text notes
        varchar(100) location
        varchar(64) idempotency_key "UK (partial)"
        timestamp created_at
    }

    WAREHOUSES {
        serial id PK
        varchar(120) warehouse_name UK
        varchar(200) location
        timestamp created_at
    }

    %% Auth & Security
    USER_SETTINGS {
        serial id PK
        integer user_id FK
        varchar(80) key
        text value
        timestamp updated_at
    }

    PASSWORD_RESET_TOKENS {
        serial id PK
        integer user_id FK
        varchar(256) token_hash UK
        timestamp expires_at
        boolean used
        timestamp created_at
    }

    USER_SESSIONS {
        serial id PK
        integer user_id FK
        varchar(64) session_token UK
        varchar(45) ip_address
        text user_agent
        boolean is_active
        timestamp last_activity
        timestamp login_at
        timestamp logout_at
        timestamp created_at
    }

    AUDIT_LOG {
        serial id PK
        integer user_id FK
        varchar(80) action
        varchar(40) target_type
        integer target_id
        jsonb detail
        varchar(45) ip_address
        timestamp created_at
    }

    MODEL_MONITORING_ALERTS {
        serial id PK
        varchar(50) sku
        varchar(30) model_name
        date alert_date
        varchar(40) alert_type
        varchar(20) severity
        varchar(30) metric
        numeric(10,3) baseline_value
        numeric(10,3) current_value
        numeric(7,2) change_percent
        text message
        text recommended_action
        varchar(20) status
        timestamp created_at
    }

    NOTIFICATIONS {
        serial id PK
        integer user_id FK
        varchar(200) title
        text message
        varchar(10) icon
        varchar(300) link
        boolean is_read
        varchar(128) dedup_key "UK (partial)"
        timestamp created_at
    }

    %% Admin & System
    SYSTEM_BACKUPS {
        serial id PK
        varchar(255) backup_name UK
        varchar(50) backup_type
        varchar(500) file_path
        bigint size
        varchar(50) status
        timestamp created_at
        integer created_by FK
        timestamp deleted_at
        boolean encrypted
        varchar(100) encryption_key_id
        varchar(64) checksum
    }

    SYSTEM_CONFIG_OVERRIDES {
        serial id PK
        varchar(80) key UK
        text value
        text description
        boolean is_sensitive
        timestamp updated_at
        integer updated_by FK
        timestamp deleted_at
    }

    SCHEDULED_AUDIT_REPORTS {
        serial id PK
        varchar(255) name UK
        text description
        varchar(10) format
        varchar(20) frequency
        json parameters
        timestamp next_run_time
        timestamp last_run_time
        boolean is_active
        timestamp created_at
        timestamp updated_at
        integer created_by FK
        integer updated_by FK
        timestamp deleted_at
    }

    IDEMPOTENCY_KEYS {
        bigserial id PK
        varchar(128) key
        integer user_id FK
        jsonb response_json
        timestamptz created_at
    }

    JOB_QUEUE {
        bigserial id PK
        text task_name
        jsonb payload
        integer priority
        text status
        integer attempts
        integer max_attempts
        timestamptz next_run
        text locked_by
        timestamptz locked_at
        timestamptz created_at
        timestamptz started_at
        timestamptz completed_at
        text error
        jsonb result
    }

    RATE_LIMIT_STATE {
        serial id PK
        varchar(255) key UK
        integer count
        timestamptz window_start
        timestamptz expires_at
        timestamptz created_at
        timestamptz updated_at
    }

    ETL_STATE {
        varchar(60) state_key PK
        text value
        timestamp updated_at
    }

    %% Data Warehouse - Dimensions
    DIM_DATE {
        date date_key PK
        smallint year
        smallint quarter
        smallint month
        varchar(12) month_name
        smallint day_of_month
        smallint day_of_week
        smallint week
        boolean is_weekend
    }

    DIM_WAREHOUSE {
        serial warehouse_key PK
        varchar(12) warehouse_code UK
        varchar(120) warehouse_name UK
        varchar(60) city
        varchar(40) region
    }

    DIM_PRODUCT {
        serial product_key PK
        varchar(80) sku UK
        varchar(150) product_name
        varchar(80) category
        integer supplier_id
        numeric(12,2) unit_price
    }

    DIM_SUPPLIER {
        serial supplier_key PK
        integer supplier_id UK
        varchar(120) supplier_name
        varchar(160) location
        numeric(5,2) reliability
        integer lead_days
    }

    %% Data Warehouse - Facts
    FACT_MOVEMENT_DAILY {
        date date_key PK,FK
        integer warehouse_key PK,FK
        integer product_key PK,FK
        integer in_qty
        integer out_qty
        integer net_qty
        numeric(14,2) in_value
        numeric(14,2) out_value
    }

    FACT_INVENTORY_DAILY {
        date date_key PK,FK
        integer warehouse_key PK,FK
        integer product_key PK,FK
        numeric(12,2) stock_on_hand
        numeric(12,2) reorder_point
        numeric(14,2) inventory_value
    }

    %% SCD Type 2 Dimensions
    DIM_PRODUCT_SCD {
        serial product_key PK
        varchar(80) sku
        varchar(150) product_name
        varchar(80) category
        varchar(80) warehouse
        integer supplier_id
        numeric(12,2) unit_price
        integer current_stock
        integer reorder_point
        timestamp valid_from
        timestamp valid_to
        boolean is_current
        varchar(64) row_hash
    }

    DIM_SUPPLIER_SCD {
        serial supplier_key PK
        integer supplier_id
        varchar(120) supplier_name
        varchar(160) location
        numeric(5,2) reliability
        integer lead_days
        numeric(12,2) spend_amount
        timestamp valid_from
        timestamp valid_to
        boolean is_current
        varchar(64) row_hash
    }

    DIM_WAREHOUSE_SCD {
        serial warehouse_key PK
        varchar(12) warehouse_code
        varchar(120) warehouse_name
        varchar(60) city
        varchar(40) region
        timestamp valid_from
        timestamp valid_to
        boolean is_current
        varchar(64) row_hash
    }

    DIM_USER {
        serial user_key PK
        integer user_id
        varchar(60) username
        varchar(150) email
        varchar(20) role
        varchar(20) oauth_provider
        boolean is_active
        timestamp valid_from
        timestamp valid_to
        boolean is_current
        varchar(64) row_hash
    }

    %% Security Analytics Facts
    FACT_LOGIN_EVENTS {
        serial event_id PK
        integer user_key FK
        timestamp login_at
        varchar(45) ip_address
        text user_agent
        varchar(20) login_method
        boolean success
        varchar(80) failure_reason
        varchar(64) session_token
    }

    FACT_SESSION_ACTIVITY {
        serial session_key PK
        integer user_key FK
        varchar(64) session_token UK
        timestamp login_at
        timestamp logout_at
        timestamp last_activity
        integer duration_sec "computed"
        varchar(45) ip_address
        text user_agent
        boolean is_active
        timestamp created_at
    }

    FACT_SIGNUP_EVENTS {
        serial event_id PK
        integer user_key FK
        timestamp signup_at
        varchar(45) ip_address
        varchar(20) signup_method
        varchar(20) oauth_provider
        boolean success
        varchar(80) failure_reason
    }

    FACT_AUDIT_DAILY {
        date date_key PK,FK
        varchar(80) action PK
        varchar(40) target_type PK
        integer user_key PK,FK
        integer event_count
    }

    ETL_WAREHOUSE_STATE {
        varchar(60) state_key PK
        text value
        timestamp updated_at
    }
```

---

## Schema Summary

| Category | Tables | Description |
|----------|--------|-------------|
| **Core Operational** | 9 | Users, Roles, Products, Suppliers, Movements, Purchase Orders, Goods Receipts, Warehouses |
| **Authentication & Security** | 7 | User settings, Password reset, Sessions, Audit log, Alerts, Notifications |
| **Administration & System** | 6 | Backups, Config overrides, Scheduled reports, Idempotency, Job queue, Rate limiting |
| **Data Warehouse (Star)** | 6 | 4 Dimensions + 2 Fact tables |
| **SCD Type 2 Dimensions** | 4 | Slowly changing dimensions for Product, Supplier, Warehouse, User |
| **Security Analytics** | 5 | Login events, Session activity, Signup events, Audit daily, ETL state |
| **ETL State** | 2 | Operational + Warehouse ETL bookkeeping |

**Total: ~39 Tables** (plus indexes, triggers, stored procedures)

---

## Key Design Patterns

1. **Soft Deletes** - All core tables use `deleted_at` timestamp instead of hard deletes
2. **Partial Unique Indexes** - Unique constraints only on live records (e.g., `products_sku_live_key`)
3. **SCD Type 2** - Full history tracking for dimensions with `valid_from`, `valid_to`, `is_current`
4. **Idempotency Keys** - Safe retry for write operations
5. **Row-Level Security** - All tables have RLS enabled (0 policies = deny-by-default for public API)
6. **Parameterized Queries** - All SQL via stored procedures (`sp_*` functions)

---

## Rendering Instructions

This Mermaid ERD can be rendered in:
- **GitHub/GitLab** - Native Mermaid support in markdown
- **VS Code** - Mermaid Preview extension
- **Obsidian/Notion** - Built-in Mermaid support
- **MkDocs** - With `mkdocs-mermaid2-plugin`
- **Online** - [Mermaid Live Editor](https://mermaid.live)

For best results, use a wide viewport as the diagram is comprehensive.