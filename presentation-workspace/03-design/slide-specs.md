# Slide Specifications — InventoryLogix Deck (20 slides)

Contract: `01-analysis/DESIGN_BRIEF.md` sequence + `03-design/design-system.md` tokens/components.
Screenshot slots reference Agent 04's capture set (`screenshots/01-login.png` … `20-monitoring.png`).
If filenames differ, map by the **slug** given per slide. "—" = no screenshot.
Status badges (Implemented / Partial / Future) required wherever evidence rules demand.

---

**1 · Cover** — *Family 1 (cover)*
Objective: establish project identity. Block A: eyebrow "MCA MINI PROJECT · 2026" (13px green). Block B: title "InventoryLogix — Inventory Logistics Optimization Dashboard" (40px navy). Block C: subtitle "Flask · PostgreSQL · Data warehouse · Analytics" (23px slate). Block D: presenter line "Submitted by [Name] · Guide: [Name]" (17px slate). Left-aligned x=56, vertically centered; 48×4px green rule above eyebrow. Footer: none. Shot: —. Technique: state name, stack, and your role in one breath.

**2 · Project Overview** — *Family 4 (card grid)*
Objective: one-slide system summary. H2 "What was built". KPI row (4 metric cards, gap 16): **100** products · **36** suppliers · **10** warehouses · **24,425** movements (values 40px navy, labels 17px slate). Below: 3 content cards — "Transactional core" (CRUD via 84+ sp_*), "Warehouse & ETL" (SCD2 dims + fact tables), "Security" (RBAC, CSP, audit, rate limits); each with badge Implemented. Shot: `02-dashboard.png` as a framed strip under cards (or omit if tight). Technique: "Everything on this deck is seeded from real DataCo data."

**3 · Problem Identification** — *Family 2 (2-col narrative)*
Objective: frame the inventory pain. Left col H2 "The problem": bullets — "Manual stock tracking across 10 warehouses", "Stockouts despite excess inventory", "No reorder visibility for 20+ SKUs", "Purchase orders tracked on spreadsheets". Right col H2 "Business impact": bullets — "₹2.31 Cr tied up in OUT-of-stock value", "Delayed supplier fulfilment", "No audit trail for movements". Stat band bottom: value "₹2.31 Cr" accent + label "OUT-value exposure (seed data)". Shot: —. Technique: anchor the ₹2.31 Cr figure; pause.

**4 · Objectives & Scope** — *Family 4 (card grid)*
Objective: state goals and boundaries. H2 "Objectives". grid-3 content cards: "Real-time stock visibility", "Reorder & EOQ guidance", "Role-based operations control" — each 17px slate bullets. Right rail: "Scope" panel on surface with badges: Backend/API — Implemented; Dashboard & reports — Implemented; Predictive ML forecasting — Future scope. Shot: —. Technique: explicitly mark what is NOT built (evidence rule 3).

**5 · Existing System & Limitations** — *Family 2 (2-col)*
Objective: contrast status quo. Left H2 "Existing approaches": bullets — "Spreadsheet-based stock logs", "Standalone ERP modules", "Manual purchase order emails". Right H2 "Limitations": bullets — "No centralized inventory truth", "Delayed low-stock detection", "Untracked, unaudited edits". Divider: 1px #DCE2E8 vertical rule between columns. Shot: —. Technique: frame as gaps the project closes, not competitors.

**6 · Proposed Solution** — *Family 2 (2-col)*
Objective: present the solution shape. Left H2 "InventoryLogix approach": bullets — "Stored-procedure driven CRUD layer", "SCD2 warehouse for history", "ETL pipeline with advisory locks", "RBAC: viewer / manager / admin". Right: stat-band stack — "84+" sp_* functions · "8" audit triggers · "3" roles. Badges: all Implemented. Shot: —. Technique: one line per mechanism; do not read bullets.

**7 · Technology Stack** — *Family 4 (card grid)*
Objective: show toolchain honestly. grid-3 cards: "Backend" (Flask, Jinja2, PostgreSQL/Supabase), "Frontend" (vanilla JS, Chart.js, Plotly, GSAP, Three.js), "Quality & Security" (pytest, CSP nonces, rate limits, parameterized SQL). Each card: heading navy 23px, items 17px slate. Footnote caption 15px: "All libraries verified in requirements.txt / templates." Shot: —. Technique: mention CSP nonces + parameterized queries as differentiators.

**8 · System Architecture** — *Family 3 (diagram-led)*
Objective: show request/data flow. Full-width diagram-frame (1168×~440): boxes left→right: **Browser (Jinja2 + vanilla JS)** → **Flask routes + AuthService** → **Stored procedures sp_\*** → **PostgreSQL (OLTP)** → **ETL thread (advisory lock)** → **Warehouse (dim_/fact_)**; arrows navy 1.5px; ONE green highlight: the ETL→warehouse edge. Side chips: "CSP nonces", "Rate limits". Caption: "Verified routes in app/". Shot: —. Technique: trace one request end-to-end with your finger.

**9 · Database Design** — *Family 3 (diagram-led)*
Objective: real schema, evidence rule 4. Diagram panel: ER boxes — `products` (100) · `suppliers` (36) · `warehouses` (10) · `purchase_orders` (87) · `goods_receipts` (38) · `inventory_movements` (24,425); warehouse band below: `dim_product`/`dim_supplier`/`dim_warehouse` → `fact_movement_daily`, `fact_inventory_daily`. Relationship lines navy; ONE green highlight: movements→fact_movement_daily. Badges: Implemented. Shot: —. Technique: "SCD2 keeps history; facts feed the reports."

**10 · Functional Modules Overview** — *Family 4 (card grid)*
Objective: inventory of features. grid-3 (6 cards, 3×2): Products · Suppliers · Purchase Orders · Movements & Stock · Reports & Analytics · Admin & Monitoring. Each: 23px navy heading, 17px slate one-liner, badge Implemented (EOQ/AI card = Partial if shown). Shot: —. Technique: "Six modules, one role model."

**11 · Dashboard & Application Interface** — *Family 5 (screenshot-led)*
Objective: prove the app runs. 7+5 split: left = shot-frame `02-dashboard.png` (or `01-dashboard.png` per manifest) with caption bar "Inventory overview — live at localhost:5000" + url-chip `http://localhost:5000/dashboard`; right = H2 "At a glance" bullets — "KPI cards: stock, ROP breaches, PO status", "Chart.js trend charts", "Theme-aware (dark default)", "Plotly lazy-loaded". Technique: click through the live app if presenting live.

**12 · Inventory & Product Management** — *Family 5 (screenshot-led)*
Objective: show CRUD + validation. Left shot-frame `03-products.png` caption "Product list — 100 DataCo SKUs" + chip `/products`; right H2 "How it works" bullets — "All writes via sp_product_*", "Trigger prevents invalid movements", "Cache busts on every CRUD", "Below-ROP SKUs flagged: 20". Badge: Implemented. Technique: point at the validation badge in the UI.

**13 · Supplier & Purchase Order Management** — *Family 5 (screenshot-led)*
Objective: show procurement flow. Left shot-frame `05-suppliers.png` (alt: PO list) caption "Suppliers & purchase orders" + chip `/suppliers`; right H2 "Flow" bullets — "36 suppliers, 87 POs seeded", "PO status transitions via sp_po_update_status", "38 goods receipts recorded", "Audit trigger logs every change". Badge: Implemented. Technique: narrate one PO from create → receipt.

**14 · Inventory Tracking & Movement** — *Family 5 (screenshot-led)*
Objective: show the movement ledger. Left shot-frame `07-movements.png` caption "Movement ledger — 24,425 records" + chip `/movements`; right H2 "Controls" bullets — "FK + negative-stock validation", "60 writes/min rate limit", "Batched dashboard queries", "ETL walks stock for accuracy". Stat mini-band: "24,425 movements". Technique: stress the negative-stock trigger.

**15 · Application Workflow** — *Family 3 (process flow)*
Objective: end-to-end user journey. Centered flow-row (5 flow-steps, 200px, navy outline): **Login (RBAC)** → **Dashboard** → **Record movement** → **ETL rebuild** → **Reports**; navy arrows; ONE green highlight on "Record movement". Sub-caption: "viewer reads · manager/admin writes". Badges under steps: Implemented. Shot: —. Technique: walk the arrows in order; 15 seconds.

**16 · Software Testing & Validation** — *Family 6 (table + metrics)*
Objective: prove quality with real numbers. KPI row: **847** passed · **1** skipped · **0** failed (values navy, "0 failed" value green). Table (full width): columns Suite | Coverage area | Result — rows: Auth & RBAC / REST API / Security helpers / Services & caching / ETL & reports / Frontend mitigations — all "Pass" (green badges). Caption: "pytest — executed on HEAD fb921bc". Shot: —. Technique: "847 passing, one deliberate skip."

**17 · Results & Implementation Highlights** — *Family 6 (metrics)*
Objective: consolidate wins. KPI row 4 cards: **84+** sp_* functions · **8** triggers · **20** below-ROP SKUs detected · **₹2.31 Cr** OUT value surfaced. grid-2 highlights cards: "Performance" (batched queries, advisory ETL lock, lazy Plotly), "Security" (CSP nonces, parameterized SQL, audit triggers) — badges Implemented. Shot: `20-monitoring.png` framed small right if space. Technique: pick two highlights, skip the rest.

**18 · Limitations & Future Scope** — *Family 2 (2-col)*
Objective: honest boundaries. Left H2 "Limitations": bullets — "Demo seed data, not production scale", "No mobile-native app", "Single-node deployment". Right H2 "Future scope": bullets — "ML demand forecasting", "Multi-tenant warehouses", "Supplier API integrations". Badges: Limitation (critical tint) / Future (neutral). Shot: —. Technique: own limitations before the examiner asks.

**19 · Conclusion** — *Family 7 (closing)*
Objective: land the takeaway. Centered block max-width 768: H2 "Conclusion" + 3 bullets — "End-to-end inventory system, fully tested", "Warehouse + ETL on real DataCo data", "Secure, role-based, audited". Stat band: "847 tests passing". Badge: Implemented. Shot: —. Technique: repeat the three-line summary verbatim; slow down.

**20 · Thank You / Questions** — *Family 1 (cover variant)*
Objective: close and invite questions. Centered: eyebrow "THANK YOU" green, title "Questions?" 40px navy, subtitle "InventoryLogix — MCA Mini Project" 23px slate, presenter/contact line 17px slate. Green rule 48×4px above title. Footer: none. Shot: —. Technique: pause, smile, invite the first question.
