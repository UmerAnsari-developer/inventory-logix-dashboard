# Issues and Fixes — InventoryLogix Presentation QA

**Validator:** Agent 06
**Date:** 2026-12-14

---

## Issues Found During Validation

### CRITICAL Issues
**None found.**

### MAJOR Issues
**None found.**

### MINOR Issues

| ID | Issue | Severity | Location | Status | Fix Applied / Recommendation |
|----|-------|----------|----------|--------|------------------------------|
| MIN-01 | Badge text contrast on colored backgrounds may be borderline for WCAG AA at 13px | MINOR | All slides with `.badge` elements (`.success`, `.neutral` variants) | **Documented** | Contrast ratios: `.success` #21865B on #E6F2EC ≈ 3.8:1; `.neutral` #5B6573 on #F4F6F8 ≈ 4.2:1. Both below 4.5:1 for normal text. Badges are supplementary labels with text content; main content passes. **Recommendation:** Increase badge font-size to 14px (large text threshold) or darken text colors slightly for AA compliance. |
| MIN-02 | Database drift since evidence capture (Supabase now shows 101 products, 37 suppliers, 89 POs, 24,426 movements vs deck's 100/36/88/24,425) | MINOR | N/A (not a deck defect) | **Documented in README** | Deck correctly reflects evidence register state at capture time (2026-12-14 16:22–16:24). README documents this. No fix needed for deck. |
| MIN-03 | Speaker notes array counting script shows only 1 entry (parsing artifact) | MINOR | HTML script NOTES array | **Verified OK** | Manual count confirms 20 entries (one per slide). Script parsing artifact only. |

### INFO / Observations

| ID | Observation | Location | Notes |
|----|-------------|----------|-------|
| INFO-01 | Screenshot `04-inventory-detail.png` present in assets but unused (mislabeled) | `assets/screenshots/`, `Live_Application_Screenshots/` | Correctly excluded from deck per evidence register correction #11. File retained for completeness. |
| INFO-02 | Light theme forced for all screenshots; app default is dark | All screenshots, Slide 11 caption | Intentional for Minimal White design consistency. Disclosed in caption and README. |
| INFO-03 | PPTX generated via PptxGenJS, rendered via PowerPoint COM automation | `Presentation_README.md` | All 20 slides native editable; visual inspection passed. |
| INFO-04 | Evidence register has 6 Unverified/Contradicted rows (R-03, R-17, R-45, R-65, R-74, R-79) | `evidence-register.md` | All 6 are explicitly corrected in the deck (wrong numbers fixed, false citations removed, source paths corrected). |
| INFO-05 | Test suite has 1 reproducible failure (`test_batch3_phase3.py:92` — audit chain broken_links) | Slide 16, R-75 | Honestly reported in deck; not hidden. |
| INFO-06 | Test suite has 1 skip (`test_po_receive_p0.py:352` — DB already has goods receipts) | Slide 16, R-77 | Honestly reported in deck; named explicitly. |

---

## Fixes Applied (from Evidence Register Mandatory Corrections)

All 11 mandatory corrections from the evidence register were **already applied** in the presentation build. No additional fixes required.

| # | Correction | Slides Affected | Verification |
|---|------------|-----------------|--------------|
| 1 | Test counts: 846 passed / 1 failed / 1 skipped (848 collected) | 1, 16, 17, 19 | ✅ Applied |
| 2 | Triggers: 10 (not 8) | 2, 6, 7, 8, 9, 17 | ✅ Applied |
| 3 | Purchase orders: 88 (not 87) | 2, 13, 17 | ✅ Applied |
| 4 | Below-ROP: query 20 vs UI 19 — delta disclosed | 12 | ✅ Applied |
| 5 | Warehouses: master 13 rows, UI 10 active — disclosed | 2, 11, 17 | ✅ Applied |
| 6 | `dim_product` has `product_name` — not claimed missing | 9 | ✅ Applied |
| 7 | Alert routing (email/Slack/webhook) implemented — not future scope | 8, 18 | ✅ Applied |
| 8 | No citation of `tests/test_reports_fact.py` | 16 | ✅ Applied |
| 9 | Modules are route groups in `ui.py`, not separate blueprints | 10, 15 | ✅ Applied |
| 10 | Analysis source: `docs/project-analysis/Project_Analysis.md` | 3, 4, 10, 18 | ✅ Applied |
| 11 | Screenshot `04-inventory-detail.png` excluded | — | ✅ Applied |

---

## Recommendations for Future Iterations

1. **Badge contrast:** Adjust `.badge` text colors or increase font-size to 14px for guaranteed WCAG AA compliance.
2. **Evidence freshness:** Re-run evidence capture immediately before final delivery if database may have drifted.
3. **Test failure:** Investigate and fix `test_batch3_phase3.py:92` (audit chain integrity) to achieve 100% pass rate.
4. **Automated validation:** Add a pre-delivery script that cross-references deck numbers against live database to catch drift automatically.

---

## Summary

| Category | Count |
|----------|-------|
| CRITICAL | 0 |
| MAJOR | 0 |
| MINOR | 3 (1 documented limitation, 1 external drift, 1 parsing artifact) |
| INFO | 6 |
| Mandatory Corrections Applied | 11/11 |

**No blocking issues.** Presentation is delivery-ready.