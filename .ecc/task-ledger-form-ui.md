# Task Ledger — Form UI (open button + 2-col + full-width actions)

## Goal
1. Link button to open the form on every page that has a data-entry form (Supplier, Purchase Orders = inline forms get a toggle button; index pages with dedicated form pages get a link button if missing).
2. Form layout = 2-column architecture (`.form-grid`).
3. Form action button = full width of the form, 2% inset left & right (`width: 96%; margin: 0 2%`).
4. Same color palette (existing vars / btn classes only, no new colors).
5. All pages (all in-app data-entry forms).
6. Backend of every form configured/verified + tested.
7. Rest of UI & services unchanged — no regressions.
8. Specialized subagents only (no `general` subagent), skills used (impeccable loaded).

## Scope decisions (assumptions)
- In-app data-entry forms: suppliers, purchase orders, product_form, movement_form, reports/submit, admin create/edit (user_management, audit_report, system_config, backup).
- EXCLUDED (untouched): auth pages, filter bars, EOQ calculator, modals (receive-goods, replenishment PO), notification mark-read forms, landing/contact.
- Inline forms on suppliers/PO start collapsed behind the open button (`hidden` attr + noscript fallback so no-JS still shows form).
- Header toolbar buttons (e.g. "Create User", "+ Add product") stay as-is unless the page has NO entry point to its form — then add a normal toolbar link (not full-width).
- Full-width 2% rule applies to: open-form button + form action buttons.

## Workstreams
| # | Owner | Files | Acceptance | Status |
|---|-------|-------|-----------|--------|
| B | backend-lead | tests/** (app/routes only if bug found) | Endpoint tests: every data-entry form POST works (create + validation redisplay); targeted pytest green | pending |
| F | frontend-lead | app/templates/**, app/static/css/style.css, app/static/js/main.js, app/templates/base.html (version bumps) | Open buttons on inline forms; all in-app forms 2-col; action buttons 96%/2% margins; palette unchanged; version bumps = md5[:8]; targeted pytest green | pending |
| R | code-reviewer | diff of B+F | No CRITICAL/HIGH findings | pending |
| V | orchestrator | — | Full pytest green; impeccable detector run once on changed targets; route smoke 200s | pending |

## Dependencies
- B before F (tests guard the UI change; avoid concurrent pytest against shared `inventory_db_test`).
- R after F; V last.

## Finalized frontend change list (verified by inspection)
Open-toggle button needed (inline forms):
- suppliers.html (Add supplier panel) — hidden by default, `.form-open-btn`
- purchase_orders.html (Create PO panel) — same

2-col conversion needed (no `.form-grid` today):
- reports_workflow/submit.html (setting-row layout → form-grid; description `.full`)
- admin/audit_report/create.html (bare form → form-grid + form-actions)
- admin/audit_report/edit.html (same)
- admin/system_config/edit.html (bare form → form-grid + form-actions)

Already `.form-grid` — only full-width action button needed:
- product_form.html, movement_form.html, admin/user_management/create+edit,
  admin/system_config/create.html, admin/backup/create.html

Entry links verified present (no change): inventory (+Add product), movement_ledger (+Add movement),
admin user_management (Create User), audit_report (Create Scheduled Report), system_config (Add Override),
backup (Create Backup), reports submit (nav link in base.html:165).

Excluded: auth pages, filter bars, EOQ calc, receive-goods/replenishment modals,
mark-ordered/auto-draft action forms, monitoring ETL button, landing/contact.

## REVISION 2 (user feedback) — supersedes the full-width open-button approach
1. Open-form button = COMPACT, top-right of the page heading (same shape/placement as inventory.html "+ Add product", `.page-actions`).
2. Form opens as a POP-UP (modal) — reuse existing `.modal-backdrop`/`.modal` pattern (receive-goods modal / `_replenishment_po_modal.html`).
3. Reorder Alerts (`replenishment_alerts.html` = title "Reorder Alerts"): title alignment via incumbent `.page-heading`+`.eyebrow`+`.heading-note`; filter bar HORIZONTAL + full width of panel; table COMPACT + sized to page; all buttons working; target page (`replenishment_product_detail.html`) aligned too; other generic pages aligned.
4. Overpass the generic template — use the app's real design system.

### Evidence: generic-template CSS gaps (grep of style.css → NO rules found)
.page-header, .page-subtitle, .filter-form, .filter-group, .actions-bar,
.table-container, .data-table, .status-badge, .text-right, .text-center, .pagination-info
Incumbent system that DOES exist: .page-heading(606) .eyebrow(614) .heading-note(640) .page-actions(648)
.table-scroll(1326) + .table-scroll.compact(1370) .pagination(1607) .pagination-btns(1616) .filter-bar(1637+3719 z-30) .empty-state(1597)

### Workstreams (rev 2)
| # | Owner | Files | Acceptance | Status |
|---|-------|-------|-----------|--------|
| B2 | backend-lead | app/routes/ui.py, tests/** | reorder/replenishment filters, CSV export, draft-PO bulk+single, product detail, pagination all work; tests added | pending |
| F2 | frontend-lead | app/templates/**, app/static/css/style.css, app/static/js/main.js | compact top-right open button + modal form (suppliers, PO); Reorder Alerts + related pages on incumbent design system; md5 bumps | pending |
| R | code-reviewer | diff B2+F2 | no CRITICAL/HIGH | pending |
| V | orchestrator | — | full pytest green; detector run once; smoke 200s | pending |

## Risks
- Frontend + backend run concurrently: frontend MUST NOT run pytest (shared inventory_db_test); it verifies via test-client scripts against the dev DB. Orchestrator runs pytest.
- `?v=` md5 enforcement (tests/test_frontend_mitigations.py) — bump after final CSS/JS state.
- `createAllDraftPOs()` is defined in `_replenishment_po_modal.html` (shared include) — it works; do not duplicate.
- Modal form POSTs to existing endpoints; invalid POST → 302 flash → modal must auto-reopen on flash error (input values are not restored by the backend — pre-existing behavior).

- `tests/test_frontend_mitigations.py` enforces `?v=` == md5[:8] of asset — must bump after CSS/JS edits.
- `hidden` attr vs author CSS: `.panel` sets no `display` → hidden works; add `[hidden]{display:none!important}` guard anyway.
- Existing tests asserting form markup may break — run full suite at end.
- PowerShell: use `;` not `&&`.
