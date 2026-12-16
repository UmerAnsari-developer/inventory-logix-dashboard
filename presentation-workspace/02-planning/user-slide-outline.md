# InventoryLogix Presentation — AUTHORITATIVE 20-Slide Content Outline

> Source: supplied directly by the user (project owner) after the planner's draft.
> **This outline overrides `slide-plan.md` wherever the two differ on content, wording,
> or slide identity.** `slide-plan.md` and `slide-specs.md` remain authoritative for
> *evidence sources, screenshots, and layout mechanics*.
>
> Verified numbers come from `04-evidence/evidence-register.md` — apply its
> "MUST change" corrections (see below).

**Design:** Premium Corporate / Minimal White · **Approach:** Hybrid · **Format:** 16:9 · **Total: 20 slides**

---

## SLIDE 1 — TITLE SLIDE
**Title:** InventoryLogix
**Subtitle:** Inventory Logistics Optimization Dashboard
**Supporting:** A Web-Based Platform for Centralized Inventory and Logistics Management
**Academic details:**
- Presented by: Umer Ansari
- Programme: Master of Computer Applications (MCA)
- Institute: DIMS Meerut
- Project Guide: Dr. Sandeep Kumar
- Academic Session: 2026–2027
**Visual:** white bg, large navy title, thin green accent line, one genuine dashboard screenshot on the right. Institute logo only if an authentic logo is available.

## SLIDE 2 — PROJECT OVERVIEW
InventoryLogix is a web-based inventory management application designed to centralize important inventory and logistics operations through a single interface. It provides structured access to product information, supplier records, purchase orders, and inventory movement information.
**Key highlights:** 1 Centralized inventory information · 2 Product and supplier management · 3 Purchase order management · 4 Inventory movement tracking · 5 Database-driven record management · 6 Web-based access to inventory operations.
**Visual:** four/five feature cards with simple icons + a small genuine screenshot. **Verify each capability against current application and source code.**

## SLIDE 3 — PROBLEM IDENTIFICATION
Intro: inventory operations become difficult when product records, supplier info, purchase transactions and stock updates are maintained through disconnected or manual processes.

| Problem | Operational Impact |
|---|---|
| Scattered inventory records | Difficulty accessing updated information |
| Manual stock updates | Possibility of incorrect stock records |
| Limited transaction visibility | Difficulty tracing inventory changes |
| Disconnected supplier information | Additional effort in supplier coordination |
| Manual purchase tracking | Difficulty monitoring purchase order status |

**Key message:** a centralized inventory management solution is needed to improve information organization, transaction visibility and operational control.
**Visual:** problem-to-impact diagram, five connected rows.
**Evidence rule:** present these as general problem statements, NOT measured findings about a specific organization.

## SLIDE 4 — PROJECT OBJECTIVES AND SCOPE
**Objectives:** develop a centralized web-based inventory management platform · organize product and supplier information · support purchase order management · maintain inventory movement records · provide database-backed inventory information · improve accessibility and organization of inventory operations.
**Included scope:** product management · supplier management · purchase order management · inventory movement and stock tracking · dashboard and inventory information · database integration and user access controls, where implemented.
**Outside current scope:** automated demand forecasting · anomaly detection · any other functionality not implemented and verified in the current application.
**Visual:** two columns — Objectives left, Project Scope right.

## SLIDE 5 — EXISTING SYSTEM AND ITS LIMITATIONS
**Existing approach:** spreadsheet-based product records · separate supplier information · manually maintained purchase records · independent stock update processes · limited centralized transaction history.
**Limitations:** 1 data duplicated across records · 2 manual updates introduce inconsistencies · 3 transaction tracking requires additional effort · 4 information distributed across multiple files · 5 access to consolidated information difficult.
**Proposed improvement:** InventoryLogix provides a centralized application and database structure for managing important inventory information.
**Visual:** comparison table

| Existing Approach | InventoryLogix |
|---|---|
| Separate records | Centralized information |
| Manual record maintenance | Application-based operations |
| Disconnected information | Related database records |
| Difficult transaction tracing | Inventory movement records |

Do NOT claim every manual limitation has been completely eliminated.

## SLIDE 6 — PROPOSED SOLUTION
Centralized web interface supported by a relational database to organize inventory-related information and operations.
**Core components:** product information management · supplier information management · purchase order processing · inventory movement tracking · centralized data storage · dashboard-based information access.
**Operational flow:** User Interaction → Flask Application → Business Logic → PostgreSQL Database → Application Response
**Key benefit:** brings related inventory information into a common application environment and supports more structured inventory operations.
**Visual:** central InventoryLogix system diagram with six surrounding capability blocks.

## SLIDE 7 — TECHNOLOGY STACK
**Frontend:** HTML5 · CSS3 · JavaScript · Jinja2 templates · Chart.js, where used.
**Backend:** Python · Flask · Flask-Login, where implemented · Flask-WTF / CSRF protection, where implemented.
**Database:** PostgreSQL · raw SQL queries · psycopg2 connectivity.
**Dev/deployment:** Git and GitHub, if used · Gunicorn, if used · Render, if used · pytest for automated testing.
**Visual:** four-layer technology stack diagram.
**Evidence rule:** check dependency files, imports, config, deployment files; REMOVE any technology not actually used.

## SLIDE 8 — SYSTEM ARCHITECTURE
**1 Presentation Layer** browser UI, HTML/CSS/JS, Jinja2-rendered pages.
**2 Application Layer** Flask routes and controllers, input validation, business logic, authentication and session management.
**3 Data Access Layer** database connection management, SQL queries, retrieval and update operations.
**4 Database Layer** PostgreSQL relational DB — inventory records, supplier records, purchase order records, inventory movement records, user records if present.
**Data flow:** user operates through browser → Flask route receives request → application logic validates and processes → SQL operations interact with PostgreSQL → application returns the response.
**Visual:** professional four-layer architecture diagram with directional arrows.
**Evidence rule:** must reflect the ACTUAL codebase, not a generic Flask architecture.

## SLIDE 9 — DATABASE DESIGN
PostgreSQL organizes application information into related tables.
**Main areas:** user and authentication information · product information · supplier information · purchase order information · inventory movement information.
**Objectives:** structured tables · PK/FK relationships · reduce duplication · referential integrity · efficient retrieval and modification.
**Visual:** actual ERD from the current database schema.
**Evidence rule:** actual table names, PKs, FKs, verified relationships, actual schema. Do NOT add removed or nonexistent tables.

## SLIDE 10 — FUNCTIONAL MODULES
**1 Dashboard** consolidated view of inventory information and operational indicators.
**2 Product Management** product information organization and maintenance.
**3 Supplier Management** supplier-related records and information.
**4 Purchase Order Management** creation, maintenance and tracking of purchase orders, per implemented functionality.
**5 Inventory Movement** records of inventory-related movements and stock changes.
**Visual:** five clean feature cards + a small screenshot or icon each.
**Evidence rule:** only modules confirmed in the current application. Do NOT include Goods Receiving, Forecasting or Anomaly Detection as implemented modules unless subsequently added and verified. (Note: modules are route groups in `app/routes/ui.py`, not separate blueprints.)

## SLIDE 11 — DASHBOARD AND APPLICATION INTERFACE
Central entry point for users to access inventory information and modules.
**Explain:** overall dashboard structure · navigation menu · information cards and indicators · available dashboard charts · access to related modules.
**Visual:** large genuine screenshot of the running dashboard + small numbered annotations identifying important interface areas.
**Evidence rule:** verify displayed metrics and charts correspond to actual dashboard queries and data. No replacement mockup.

## SLIDE 12 — PRODUCT AND INVENTORY MANAGEMENT
**Product management:** how users access and maintain product information.
**Inventory information:** how the system stores and presents inventory-related information.
**Points:** product identification · product details and categorization if implemented · stock quantity information · product record maintenance · inventory information retrieval.
**Visual:** actual product management screenshot as main visual + small workflow: Product Entry → Validation → Database Storage → Product Listing
**Evidence rule:** verify form fields, validation, routes, database operations, actual stock-related functionality.

## SLIDE 13 — SUPPLIER AND PURCHASE ORDER MANAGEMENT
**Supplier management:** how supplier records are organized and accessed.
**PO management:** how purchase orders are handled.
**Key information:** supplier details · supplier-product association if implemented · purchase order creation · purchase order details · purchase order status · purchase order record retrieval.
**Visual:** split slide — supplier management screenshot + purchase order management screenshot.
**Evidence rule:** verify actual supplier and PO workflows. Do NOT invent approval, payment, receiving or delivery functionality.

## SLIDE 14 — INVENTORY MOVEMENT AND STOCK TRACKING
**Explain:** inventory movement records · movement type if supported · product association · quantity changes · transaction history · stock update process.
**Workflow:** Inventory Operation → Movement Record → Database Update → Updated Inventory Information
**Visual:** real inventory movement page screenshot + simple process diagram.
**Evidence rule:** confirm how stock quantities are updated and whether movement records are stored and retrieved by the current application.

## SLIDE 15 — APPLICATION WORKFLOW
Eight numbered steps:
1 User opens the InventoryLogix application · 2 user accesses it using the implemented authentication process · 3 user navigates to an available functional module · 4 user enters or updates relevant information · 5 application validates the submitted information · 6 Flask processes the request · 7 PostgreSQL stores or retrieves the required records · 8 application displays the resulting information.
**Visual:** horizontal or vertical process flow with eight numbered steps.
**Technical explanation:** interaction between frontend templates, Flask routes, business logic, database queries and browser responses.
**Evidence rule:** use an actual workflow demonstrated in the application; adjust the sequence to match the implemented process.

## SLIDE 16 — SOFTWARE TESTING AND VALIDATION
**Testing approach:** the testing methods actually used. Categories only where performed: functional testing · input validation testing · boundary testing · invalid input testing · database operation testing · authentication and authorization testing · integration testing.

| Test Scenario | Input / Action | Expected Result | Actual Result |
|---|---|---|---|
| Valid product entry | Valid product details | Record saved | record actual |
| Invalid product entry | Missing required data | Validation response | record actual |
| Supplier retrieval | Open supplier list | Supplier records displayed | record actual |
| Purchase order operation | Submit valid order data | Correct processing | record actual |
| Inventory movement | Perform supported stock operation | Correct movement result | record actual |

**Visual:** compact testing table + small testing lifecycle diagram.
**Evidence rule:** ONLY report executed test cases with actual pass/fail results and counts from real execution.

## SLIDE 17 — RESULTS AND IMPLEMENTATION HIGHLIGHTS
A web-based application bringing important inventory management operations together in a centralized environment.
**Implementation highlights:** Flask-based web application · PostgreSQL for structured storage · product and supplier management functionality · purchase order management functionality · inventory movement information · browser-based interface · tested implemented functionality using available test procedures.
**Results — three sections:** **Implemented Capabilities** (verified modules) · **Technical Outcomes** (verified technologies and architecture) · **Testing Outcomes** (actual executed test results).
**Visual:** dashboard-style layout with real screenshots and evidence-backed metrics.
**RULE:** do NOT invent performance improvements, revenue savings, stockout reductions or user adoption statistics. Quantitative metrics only when supported by actual project data and reproducible calculations.

## SLIDE 18 — LIMITATIONS AND FUTURE SCOPE
**Current limitations** (only ones applicable to the actual project): limited integration with external systems · limited automation of replenishment decisions · dependence on accurate user-entered data · scalability and deployment constraints · limited reporting or export functionality.
**Future enhancements (label PROPOSED, not implemented):** 1 advanced inventory reporting · 2 automated reorder recommendations · 3 external ERP or accounting integration · 4 barcode-based inventory operations · 5 multi-warehouse inventory management · 6 mobile-friendly operational workflows.
**Visual:** two columns — Current Limitations / Future Enhancements.

## SLIDE 19 — CONCLUSION
InventoryLogix demonstrates development of a centralized web-based application for organizing important inventory and logistics management activities. It combines a browser-based interface, Flask application logic and PostgreSQL database storage to support product management, supplier information, purchase order operations and inventory movement tracking.
**Key takeaways:** centralized inventory information · structured database management · modular application design · web-based operational access · testing and validation of implemented functionality.
**Closing statement:** "InventoryLogix provides a foundation for more organized and accessible inventory management, with opportunities for further automation and operational improvements."
**Visual:** minimal white, prominent navy conclusion, three green-highlighted takeaways.

## SLIDE 20 — THANK YOU
**Title:** Thank You · **Supporting:** Questions & Discussion · **Footer:** InventoryLogix | MCA Project Presentation
**Visual:** clean white, large navy title, green accent line, small genuine application screenshot or project logo if available. No decorative graphics.

---

# GLOBAL PRESENTATION RULES
1. Consistent Premium Corporate / Minimal White theme.
2. 16:9 widescreen format.
3. Concise, readable slide content.
4. Actual project screenshots and verified diagrams only.
5. Do not fabricate project metrics or test results.
6. Use the actual database schema for the ERD.
7. Distinguish implemented features from future scope.
8. Short source references on technical research slides.
9. Speaker notes for explanations that do not fit on slides.
10. All slides must render correctly in BOTH HTML and PPTX.

# REQUIRED OUTPUT FILES
`InventoryLogix_Presentation.html` · `InventoryLogix_Presentation.pptx` · `Presentation_Evidence_Register.md` · `Presentation_QA_Report.md` · `Presentation_README.md` · `Live_Application_Screenshots/`
The PPTX must be a real, downloadable, editable PowerPoint file. Verify it opens successfully before delivery.

---

# EVIDENCE CORRECTIONS THAT MUST BE APPLIED (from `04-evidence/evidence-register.md`)
1. **Tests: `847 passed / 1 skipped` is WRONG.** True result: **846 passed / 1 failed / 1 skipped (848 collected)** — failure `tests/test_batch3_phase3.py:92`, skip `tests/test_po_receive_p0.py:352`. Use the true numbers and state the failure honestly.
2. Triggers: **10**, not 8.
3. Purchase orders: **88**, not 87.
4. Below-ROP: query returns 20, UI shows 19 — **pick one and disclose the delta** rather than silently using 20.
5. Warehouses: master table has **13 rows**; describe as "10 active" only if verified, otherwise state the row count.
6. `dim_product` **does** have `product_name` — do not claim it lacks name columns.
7. Alert routing to email/Slack/webhook **is implemented** — do not present it as future scope.
8. Remove any citation of `tests/test_reports_fact.py` — it does not exist.
9. Slide 10: modules are **route groups in `app/routes/ui.py`**, not separate blueprints.
10. `01-analysis/project-analysis.md` was never produced; use `docs/project-analysis/Project_Analysis.md` as the analysis source.
11. `04-inventory-detail.png` is mislabeled (shows Inventory Ledger with a "Product not found" toast). Do not use it, or caption it accurately.
