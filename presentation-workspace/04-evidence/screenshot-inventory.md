# Screenshot Inventory — InventoryLogix Presentation Evidence

**Source of truth for capture context:** `capture_screenshots.py` (Playwright, headless Chromium) — recovered at
`C:\Users\UMER\AppData\Local\Temp\opencode\capture_screenshots.py`. All 20 PNGs were captured from the **live
application at `http://localhost:5000`** on **2026-12-14, 16:22–16:24** (system clock), viewport **1600×900**,
`device_scale_factor=1`, `full_page=False`.

**Common capture facts (apply to every row):**

- **Role:** rows 02–20 were captured after a real form login as the seeded **admin** demo account (credentials are the
  documented demo pair `admin / Admin@123`; never a real user). Row 01 is **anonymous** (pre-login).
- **Theme:** the capture script **forced light theme** via `localStorage` (`stockflow-theme=light`, `theme=light`).
  The application's source default is **dark** (`app/templates/base.html:21`) — every screenshot is therefore a genuine
  render, but not the default theme. Slide copy must not claim "screenshots show the default dark theme".
- **Read-only:** the script only performs `GET` navigations plus the login POST; no data was created, edited or deleted.
- **Authenticity:** every file is an unedited Playwright PNG (no cropping, retouching or compositing). Filenames are the
  script's slugs. Verification method per row combines (a) the manifest route/role, (b) authenticated HTTP H1/string
  checks in `research/route-h1-check.txt` and `research/kpi-http-check.txt`, and (c) PIL pixel analysis of the active
  report-tab pill for rows 12–17.
- **Known defect — exactly one mislabeled file:** `04-inventory-detail.png`. See row 4.

---

## Inventory

| Filename | Route | Role required | Genuine data shown | Which slide | Capture notes | Authenticity confirmation |
|---|---|---|---|---|---|---|
| `01-login.png` | `/auth/login` | anonymous (no session) | Login screen: username/password form with `csrf_token` field, Three.js blurred background, InventoryLogix branding | 11 (inset) | Captured before login; light theme forced; viewport 1600×900 | Genuine Playwright capture; route returns HTTP 200 (`route-h1-check.txt`); login POST requires `csrf_token` (verified) |
| `02-dashboard.png` | `/` (Dashboard Overview) | admin | KPI cards: Inventory Value **760,314** (+918.8% vs last month), Reorder Risk **19** (0 critical · 19 monitor), Units Moved Today 0, Stock Health **81%**, "AI Savings (YTD) ₹58.4K" (app-displayed label only); movement chart, inventory mix, reorder queue; user badge `Admin` | 11 (primary) | After admin login; 1.4 s settle before shutter | Genuine; authenticated `GET /` returns the same KPI strings (`kpi-http-check.txt`) and `<div class="user-role">Admin</div>` |
| `03-inventory-ledger.png` | `/inventory` | admin | Inventory Ledger table, "Showing 20 of 100 products", stock vs ROP columns, EOQ column | 12 (strip) | Light theme | Genuine; `GET /inventory` contains "Inventory Ledger" + 100 (`kpi-http-check.txt`) |
| `04-inventory-detail.png` | requested `/products/1` → **302 to `/inventory`** | admin | **MISLABELED:** shows the **Inventory Ledger** (same page as 03) plus a bottom-right **"Product not found" toast** — there is **no product-detail route** in the app | **Not assigned in the slide plan (spare) — do NOT use as a product-detail shot** | Script note said "Product detail (if routed)"; the app has no such route, so the capture fell through to the redirect target with an error toast | Genuine capture, wrong label. Evidence: route check shows `/products/1` → 200 then redirect to `/inventory` (`route-h1-check.txt`); pixel diff vs `03` = 0.25 mean (near-duplicate), 1,334 differing pixels confined to rows 832–857, cols 1238–1450 (the toast) |
| `05-product-form.png` | `/products/new` | admin | Add-product form (SKU, name, stock, ROP, price, warehouse fields) posting to product CRUD procedures | 12 (primary) | Light theme | Genuine; manifest route + product CRUD procedures verified in source (`procedures.sql`) |
| `06-suppliers.png` | `/suppliers` | admin | Supplier Directory table (36 suppliers seeded) | 13 | Light theme | Genuine; manifest route; supplier count verified by DB query (R-12) |
| `07-purchase-orders.png` | `/purchase-orders` | admin | PO **kanban** with status columns and **RECEIVE** buttons; total/open/received counts | 13 | Light theme | Genuine; live page shows Total **88** / Open **50** / Received **38** (`kpi-http-check.txt` on `/reports?tab=procurement`), matching DB counts |
| `08-reorder-alerts.png` | `/replenishment/alerts` | admin | **Reorder Alerts** table with Deficit and Suggested-order columns | 12 (inset) | Light theme | Genuine; H1 = "Reorder Alerts" confirmed over HTTP (`route-h1-check.txt`); page strings "Deficit"/"Suggested" confirmed (`kpi-http-check.txt`) |
| `09-procurement-queue.png` | `/reorder-alerts` | admin | **Procurement Queue**: "19 products below their reorder point · 0 critical · 19 warning", per-row **MARK ORDERED** actions | 13 | Light theme; route slug is intentionally swapped vs filename (queue lives at `/reorder-alerts`) | Genuine; H1 = "Procurement Queue" confirmed over HTTP; strings "below their reorder"/"MARK ORDERED" confirmed; pixel-diff vs `08` ≥ 12 → genuinely distinct pages |
| `10-movements.png` | `/movements` | admin | Movement Ledger, "Showing 20 of **24425** movements", IN/OUT/RETURN types | 14 (inset) | Light theme | Genuine; `GET /movements` contains `24425` + "Movement Ledger" (`kpi-http-check.txt`); DB count 24,425 (R-15) |
| `11-movement-form.png` | `/movements/new` | admin | Record-movement form (type, SKU, quantity, warehouse) that triggers `sp_movement_create` validation | 14 (primary) | Light theme | Genuine; manifest route; procedure verified in `procedures.sql` |
| `12-reports-overview.png` | `/reports?tab=overview` | admin | Executive Summary KPIs: ₹**760,314** inventory value · **5,035** units · Stock Health **79** · Below Reorder Point **19** · Out of stock 0 · Open POs **50** (₹**1,326,041** committed) | 17 (inset) | Light theme; report tab screenshots pixel-verified (active pill luminance 165 vs 237 background) | Genuine; active tab = **Executive Summary** matches filename; all KPI strings confirmed by authenticated fetch (`kpi-http-check.txt`) |
| `13-reports-warehouse.png` | `/reports?tab=warehouse` | admin | Warehouse Analytics: WAREHOUSES, "active locations", LOW STOCK widgets | 10 or 17 (spare) | Light theme; tab pill pixel-verified | Genuine; active tab = **Warehouse Analytics** matches filename; strings confirmed over HTTP |
| `14-reports-supplier.png` | `/reports?tab=supplier` | admin | Supplier Analytics: **36** suppliers · ₹**2,313,740** spend · **91.0%** reliability · **15.0d** lead time · **6** at-risk | 10 or 17 (spare) | Light theme; tab pill pixel-verified | Genuine; active tab = **Supplier Analytics** matches filename; strings confirmed over HTTP |
| `15-reports-procurement.png` | `/reports?tab=procurement` | admin | Procurement Analytics: Total **88** / Open **50** (16 draft, 18 approved, 16 in transit) / Received **38** | 10 or 17 (spare) | Light theme; tab pill pixel-verified | Genuine; active tab = **Procurement Analytics** matches filename; strings confirmed over HTTP |
| `16-reports-sales.png` | `/reports?tab=period` | admin | Sales Performance (period-based fact reporting) | 10 or 17 (spare) | Light theme; tab pill pixel-verified | Genuine; active tab = **Sales Performance** matches filename (`tab=period` maps to that tab) |
| `17-reports-inventory-health.png` | `/reports?tab=reorder` | admin | Inventory Health analytics from fact tables (reorder/stock-health view) | 17 (inset) | Light theme; tab pill pixel-verified | Genuine; active tab = **Inventory Health** matches filename |
| `18-eoq.png` | `/eoq-calculator` | admin | EOQ Calculator: **134 units** (D=1200, S=45, H=6, lead 14 d, SS=20 → 8.9 orders/yr, ROP 66, ₹805/yr), cost-curve chart, sqrt formula, "Cost curve" label | 10 (module card) | Light theme | Genuine; `GET /eoq-calculator` contains `134`, `sqrt`, "Cost curve" (`kpi-http-check.txt`) |
| `19-warehouses.png` | `/warehouses` | admin | Warehouse Operations: **10** warehouse cards (WH-Pune, WH-Noida, WH-Hyderabad…), SKUs per warehouse | 10 (module card) | Light theme; 10 cards = `dim_warehouse` rows (master `warehouses` table has 13 — see R-82) | Genuine; `GET /warehouses` contains WH-Noida/WH-Hyderabad/SKUs (`kpi-http-check.txt`) |
| `20-monitoring.png` | `/monitoring` | admin | System Monitoring: "Active Sessions", **RUN WAREHOUSE ETL** button, DB stats; ETL status section is **below the fold** in this viewport | 10 (module card) | Light theme; 1600×900 viewport cuts the ETL status panel — do not caption this shot as showing ETL run output | Genuine; `GET /monitoring` contains "Active Sessions", "ETL" (`kpi-http-check.txt`); ETL status not visible in frame → caption carefully |

---

## Verification summary

- **20 of 20 PNGs** exist, are 1600×900, and trace to `capture_screenshots.py` routes (manifest match).
- **19 of 20** filenames match the screen actually shown (route H1 + KPI strings + tab-pill luminance).
- **1 mislabel:** `04-inventory-detail.png` shows Inventory Ledger + "Product not found" toast (route does not exist).
  Flagged, **not relabeled**. The slide plan's screenshot table does not assign 04 to any slide, so the fix is simply:
  do not use it, or caption it honestly as "no product-detail route; errors surface as toasts".
- **Theme caveat:** all shots are light theme (capture-forced); app default is dark.
- No screenshot was generated, edited, or composited. No private/customer data appears in any frame (seeded demo data only).
