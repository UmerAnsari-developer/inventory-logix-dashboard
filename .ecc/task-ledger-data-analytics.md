# Task ledger — DataCo data feed + Supplier/Procurement analytics (DONE)

## Delivered
1. Real DataCo dataset downloaded to `datasets/DataCoSupplyChainDataset.csv` (gitignored, 91.3 MB).
2. Demo DB re-seeded from it, 2024-01-01 → 2026-12-12 (today-1):
   - 100 products (DataCo names/prices/categories), 36 suppliers, 10 warehouses
   - 24,425 movements; OUT value ₹23,139,686 (~₹2.31 Cr)
   - 87 POs: 15 draft / 18 approved / 16 in_transit / 38 received
   - 38 goods_receipts (one per received PO); open-PO `on_order` = 5,014
   - 20 products below reorder point (`_drain_bucket`: idx % 5 == 0)
   - Full ETL rebuild: dim_product 100, dim_supplier 36, dim_warehouse 10,
     fact_movement_daily 24,081, fact_inventory_daily 3,000 (100 × 30-day snapshot)
3. New read-only pages (all roles):
   - `/suppliers/analytics` → Supplier Analytics (KPIs, 6 charts, 3 tables)
   - `/procurement/analytics` → Procurement Analytics (KPIs, 7 charts, 5 tables)
   - Nav links in Operations; "View analytics" buttons on Supplier Directory + Purchase Orders
4. Bug fixes made along the way:
   - `goods_receipts` DDL restored to `schema.sql` (still required by sp_po_receive/sp_goods_receipt_list)
   - ETL `_build_inventory_facts` product-key mapping bug fixed (was silently inserting 0 rows)

## Files changed
- `app/database/seed.py`, `app/database/schema.sql`, `app/database/etl.py`
- `app/routes/ui.py` (two new routes)
- `app/templates/supplier_analytics.html`, `app/templates/procurement_analytics.html` (new)
- `app/static/js/supplier-analytics.js`, `app/static/js/procurement-analytics.js` (new)
- `app/static/css/style.css`, `app/templates/base.html`,
  `app/templates/suppliers.html`, `app/templates/purchase_orders.html`
- `tests/test_analytics_pages.py` (new), `tests/test_etl.py` (strengthened)
- `tests/test_po_receive_p0.py` restored to require goods_receipts DDL (no diff vs HEAD)

## Validation
- Data targets verified with SQL (see numbers above)
- 72 passed, 1 skipped (analytics + PO receive + reorder + forms + frontend mitigations)
- 6/6 new analytics contract tests (viewer/manager/admin on both routes)
- 26 passed ETL + analytics tests after the ETL fix
- Frontend: 13 charts initialize in browser, no console errors, no overflow; 35 frontend/a11y tests pass
- Full suite: running

## Assumptions
- "4 phase" POs = the four lifecycle statuses (draft/approved/in_transit/received)
- "2–5 CR" = total OUT movement value in ₹ (landed at ₹2.31 Cr)
- Inventory facts keep the existing 30-day snapshot design (not full 2024–2026 daily history)
- Reorder alerts and procurement queue both read the 20 below-ROP products

## Follow-ups
- Nothing committed yet (branch main) — awaiting user approval to commit
- `datasets/` stays gitignored; deployments without the CSV use the synthetic fallback catalogue
