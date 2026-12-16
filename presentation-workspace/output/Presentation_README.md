# InventoryLogix — MCA Project Presentation

**Project:** Inventory Logistics Optimization Dashboard  
**Author:** Umer Ansari (MCA, DIMS Meerut)  
**Guide:** Dr. Sandeep Kumar  
**Session:** 2026–2027

---

## Deliverables

| File | Description |
|------|-------------|
| `InventoryLogix_Presentation.html` | **Interactive HTML deck** — 20 slides, full-width fluid layout, professional navy/emerald palette, split visual/description layouts, keyboard/wheel/touch navigation, grid overview (G), speaker notes (N), fullscreen (F), progress bar, hash deep-linking, prefers-reduced-motion support |
| `InventoryLogix_Presentation.pptx` | **Editable PowerPoint** — 20 slides at template-native 20×11.25 in, 6 live screenshots embedded, built via python-pptx from template design |
| `Presentation_Evidence_Register.md` | 94-row claim→source register (74 Verified / 14 Partial / 6 Unverified) |
| `Presentation_QA_Report.md` | QA verdict: **PASS** (browser automation + evidence cross-check) |
| `Live_Application_Screenshots/` | 20 genuine captures (admin session, light theme, 1600×900) |

---

## Opening Instructions

### HTML (recommended for presentation)
```bash
# Windows
start "" presentation-workspace/output/InventoryLogix_Presentation.html

# Or double-click the file in Explorer
```

**Controls:**
| Key | Action |
|-----|--------|
| `→` / `Space` / `PageDown` | Next slide |
| `←` / `PageUp` | Previous slide |
| `Home` | First slide |
| `End` | Last slide |
| `G` | Grid overview (click thumbnail to jump) |
| `N` | Toggle speaker notes |
| `F` | Fullscreen |
| Mouse wheel | Navigate (debounced) |
| Touch swipe | Navigate |
| HUD buttons | Prev / Next / Notes / Grid |

### PPTX
Open in Microsoft PowerPoint — fully editable, all text/shapes/images selectable.

---

## Slide Map

| # | Title | Visual |
|---|-------|--------|
| 1 | Title | Dashboard screenshot (right) |
| 2 | Project Overview | 6 capability cards + dashboard |
| 3 | Problem Identification | 5 problem→impact rows + ledger screenshot |
| 4 | Objectives & Scope | 3-column grid (Objectives / Included / Outside) |
| 5 | Existing System & Limitations | Limitations list + comparison table |
| 6 | Proposed Solution | 6 capability cards + operational flow |
| 7 | Technology Stack | 4-layer cards |
| 8 | System Architecture | 4-layer cards + data flow |
| 9 | Database Design | 6 area cards + warehouse note |
| 10 | Functional Modules | 5 module cards |
| 11 | Dashboard & Application Interface | Full dashboard screenshot + annotations |
| 12 | Product & Inventory Management | Inventory ledger screenshot + workflow |
| 13 | Supplier & Purchase Order Management | Split: suppliers / purchase orders |
| 14 | Inventory Movement & Stock Tracking | Movements screenshot + process flow |
| 15 | Application Workflow | 8 numbered step cards |
| 16 | Software Testing & Validation | 4 metric cards + category list + monitoring |
| 17 | Results & Implementation Highlights | 3 outcome cards + 6 measured figures |
| 18 | Limitations & Future Scope | Two columns + warehouses screenshot |
| 19 | Conclusion | 5 takeaway cards + closing quote |
| 20 | Thank You | Login screenshot |

---

## Evidence Corrections Applied

1. **Tests:** 846 passed / 1 failed / 1 skipped (848 collected) — failure `tests/test_batch3_phase3.py:92`, skip `tests/test_po_receive_p0.py:352`
2. **Triggers:** 10 (not 8)
3. **Purchase orders:** 88 (not 87)
4. **Below-ROP:** query 20 vs UI 19 — delta disclosed
5. **Warehouses:** master 13 rows / 10 active — both stated
6. **`dim_product`** has `product_name` — not claimed missing
7. **Alert routing** to email/Slack/webhook **implemented** — not future scope
8. No citation of `tests/test_reports_fact.py`
9. Modules = route groups in `app/routes/ui.py`
10. Analysis source: `docs/project-analysis/Project_Analysis.md`
11. Screenshot `04-inventory-detail.png` excluded (mislabeled — shows "Product not found" toast)

---

## Verification Log

| Check | Result |
|-------|--------|
| HTML viewport fit (5 sizes) | ✅ No overflow |
| All 11 screenshots load | ✅ 0 broken |
| Logo (SVG) loads | ✅ |
| Keyboard navigation | ✅ |
| Wheel/touch navigation | ✅ |
| Grid overview (G) | ✅ |
| Speaker notes (N) | ✅ |
| Fullscreen (F) | ✅ |
| Progress bar / counter | ✅ |
| Hash deep-linking | ✅ |
| prefers-reduced-motion | ✅ |
| PPTX renders 20 slides | ✅ |
| PPTX screenshots embedded | ✅ (slides 11, 14–19) |
| Content vs Evidence Register | ✅ All corrections applied |

---

## Known Limitations (disclosed in presentation)

- Limited external system integration
- Limited replenishment automation
- User-entered data dependency
- Scalability/deployment constraints
- Limited reporting/export
- Future enhancements explicitly labelled **PROPOSED**

---

## File Structure

```
presentation-workspace/output/
├── InventoryLogix_Presentation.html      # 58 KB
├── InventoryLogix_Presentation.pptx      # 2.4 MB
├── InventoryLogix_Presentation_GenOffice.pptx  # 25 MB (GenOffice build)
├── InventoryLogix_Presentation_Template.pptx   # 27 MB (original template)
├── Presentation_Evidence_Register.md     # 23 KB
├── Presentation_QA_Report.md             # 10 KB
├── Presentation_README.md                # 7 KB
└── Live_Application_Screenshots/         # 20 PNGs
    ├── 01-login.png
    ├── 02-dashboard.png
    ├── 03-inventory-ledger.png
    ├── 05-product-form.png
    ├── 06-suppliers.png
    ├── 07-purchase-orders.png
    ├── 08-reorder-alerts.png
    ├── 09-procurement-queue.png
    ├── 10-movements.png
    ├── 11-movement-form.png
    ├── 12-reports-overview.png
    ├── 13-reports-warehouse.png
    ├── 14-reports-supplier.png
    ├── 15-reports-procurement.png
    ├── 16-reports-sales.png
    ├── 17-reports-inventory-health.png
    ├── 18-eoq.png
    ├── 19-warehouses.png
    └── 20-monitoring.png
```

---

## Notes

- **Original template** (`White Blue and Grey Modern Startup Pitch Deck Presentation.pptx`) was partially modified by GenOffice — consider restoring from backup if needed.
- **Live Render demo** currently suspended (503); SMTP reset email fails (`SMTPServerDisconnected`).
- **Full pytest run** last confirmed 846/1/1 — latest CSS/template changes not re-validated against full suite.
- No application code modified — all presentation artifacts under `presentation-workspace/`.