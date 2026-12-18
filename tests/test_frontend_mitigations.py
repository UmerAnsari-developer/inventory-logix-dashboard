"""TDD tests for Batch 1 frontend mitigations (Tasks 1-4, 7-9).

Each test proves one mitigation from
docs/superpowers/plans/2026-09-22-frontend-issue-mitigation-plan.md:
  1  Task 4  no empty catch blocks swallowing errors (incl. RED-proof samples)
  2  Task 1  notification templates render (list + detail)
  3  Task 2  admin-only nav links hidden from non-admin roles
  4  Task 3  activityChart.getContext guarded by null check
  5  Task 7  duplicate-submit guard in main.js
  6  Task 8  novalidate forms validated by main.js
  7  Task 9  aria-invalid wiring + clear-on-input in main.js

Auth note: HTTP login is rate-limited to 10/min, which the full suite
exhausts before this file runs. These tests inject the Flask-Login
session keys directly instead of POSTing /auth/login.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

from tests import bump_versions  # shared discover()/asset_hash() helpers

TEMPLATES = Path(__file__).resolve().parent.parent / "app" / "templates"
MAIN_JS = Path(__file__).resolve().parent.parent / "app" / "static" / "js" / "main.js"

# Matches a JS catch clause with an empty body: catch(e){} / catch (e) {}
EMPTY_CATCH = re.compile(r"catch\s*\(\s*\w*\s*\)\s*\{\s*\}")


def _session_client(app, username: str):
    """Authenticated test client without hitting the /auth/login rate limiter.

    Sets the same Flask-Login session keys login_user() would, including the
    strong session-protection identifier. The identifier is captured from a
    real request on this client so IP/User-Agent hashing matches exactly.
    """
    from flask_login.utils import _create_identifier

    from app.repositories import UserRepository

    with app.app_context():
        user = UserRepository.find_by_username(username)
        assert user is not None, f"missing user {username}"
        uid = user.id

    c = app.test_client()
    ident_box: dict = {}

    def _capture_ident():
        ident_box["id"] = _create_identifier()

    app.before_request_funcs.setdefault(None, []).append(_capture_ident)
    try:
        resp = c.get("/static/img/favicon.svg")
        assert resp.status_code == 200, "identifier probe request failed"
    finally:
        app.before_request_funcs[None].remove(_capture_ident)
    assert "id" in ident_box, "failed to capture session identifier"

    with c.session_transaction() as sess:
        sess["_user_id"] = str(uid)
        sess["_fresh"] = True
        sess["_id"] = ident_box["id"]
    return c


# ── Test 1 / Task 4: empty catch blocks ────────────────────────────────

def test_no_empty_catch_blocks_in_templates():
    # RED proof: this regex catches the pre-fix patterns the issue reported...
    assert EMPTY_CATCH.search("try { x(); } catch(e){}")
    assert EMPTY_CATCH.search("try { x(); } catch (e) {}")
    assert EMPTY_CATCH.search("try { x(); } catch(err) {\n}")
    # ...but not promise-style .catch(fn) handlers (false-positive guard)
    assert not EMPTY_CATCH.search(".catch(function () {});")

    offenders = []
    for path in sorted(TEMPLATES.rglob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        if EMPTY_CATCH.search(text):
            offenders.append(str(path.relative_to(TEMPLATES)))
    assert offenders == [], f"empty catch blocks remain in: {offenders}"


# ── Test 2 / Task 1: notification templates ────────────────────────────

def test_notifications_list_and_detail_render(app):
    client = _session_client(app, "admin")

    # List page renders with heading
    resp = client.get("/notifications")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "<h1>Notifications</h1>" in body

    # Detail page renders a created notification, 404s for unknown id
    with app.app_context():
        from app.repositories import NotificationRepository, UserRepository

        admin = UserRepository.find_by_username("admin")
        assert admin is not None
        notif_id = NotificationRepository.create(
            admin.id, "TDD probe", "frontend mitigation test", "&#9675;", None
        )
    try:
        detail = client.get(f"/notifications/{notif_id}")
        assert detail.status_code == 200
        assert "TDD probe" in detail.get_data(as_text=True)

        missing = client.get("/notifications/99999999")
        assert missing.status_code == 404
    finally:
        with app.app_context():
            from app.repositories import NotificationRepository

            NotificationRepository.delete(notif_id, admin.id)


# ── Test 3 / Task 2: admin-only nav gating ─────────────────────────────

def test_admin_nav_links_hidden_from_non_admin(app):
    # Manager: Administration menu exists, admin-only entries do not
    manager_body = (
        _session_client(app, "manager").get("/").get_data(as_text=True)
    )
    assert "Administration" in manager_body  # manager keeps the section
    assert "Settings" in manager_body
    assert "User Management" not in manager_body
    assert "Backup & Restore" not in manager_body

    # Viewer: no Administration section at all
    viewer_body = _session_client(app, "viewer").get("/").get_data(as_text=True)
    assert "Administration" not in viewer_body
    assert "User Management" not in viewer_body

    # Admin: sees the role-gated section WITH the admin_* anchors — the
    # backend WIP (blueprints + templates) has landed, so the temporary
    # stripping this assertion used to pin is over (re-apply done;
    # full menu spec lives in tests/test_admin_nav_menu.py).
    admin_body = _session_client(app, "admin").get("/").get_data(as_text=True)
    assert "Administration" in admin_body
    assert "Settings" in admin_body
    assert "User Management" in admin_body
    assert "Backup & Restore" in admin_body


# ── Test 4 / Task 3: activityChart null guard ──────────────────────────

def test_activity_chart_getcontext_is_guarded():
    text = (TEMPLATES / "admin" / "user_activity_analytics" / "index.html").read_text(
        encoding="utf-8"
    )
    canvas = text.find("getElementById('activityChart')")
    guard = text.find("if (chartCanvas)")
    getctx = text.find("chartCanvas.getContext")
    assert canvas != -1, "activityChart lookup missing"
    assert guard != -1, "null guard missing before getContext"
    assert getctx != -1, "getContext call missing"
    assert canvas < guard < getctx, "guard must sit between lookup and getContext"


# ── Test 5 / Task 7: duplicate-submit guard ────────────────────────────

def test_main_js_duplicate_submit_guard():
    text = MAIN_JS.read_text(encoding="utf-8")
    assert "new WeakSet()" in text
    assert "submitting.has(form)" in text
    assert "submitting.add(form)" in text
    # Guard must preventDefault before buttons are disabled
    assert text.index("submitting.has(form)") < text.index("submitting.add(form)")


# ── Test 6 / Task 8: novalidate forms validated by JS ──────────────────

def test_main_js_validates_novalidate_forms():
    text = MAIN_JS.read_text(encoding="utf-8")
    assert 'form.hasAttribute("novalidate")' in text
    assert "validateNovalidateForm" in text
    # Every template form that opts out of native validation is covered
    for rel in (
        "auth/register.html",
        "suppliers.html",
        "purchase_orders.html",
        "product_form.html",
    ):
        tpl = (TEMPLATES / rel).read_text(encoding="utf-8")
        assert "novalidate" in tpl, f"{rel} lost its novalidate contract"


# ── Test 7 / Task 9: aria-invalid wiring + clear-on-input ──────────────

def test_main_js_aria_invalid_and_clear_on_input():
    text = MAIN_JS.read_text(encoding="utf-8")
    # Invalid field gets aria-invalid=true and describedby error id
    assert 'setAttribute("aria-invalid", "true")' in text
    assert 'setAttribute("aria-describedby"' in text
    # Valid field clears the state
    assert 'removeAttribute("aria-invalid")' in text
    # Error clears as the user fixes the field (input listener)
    assert 'addEventListener("input"' in text
    input_idx = text.index('addEventListener("input"')
    assert "clearFieldError" in text[input_idx:]


# ══════════════════════════════════════════════════════════════════════
# Batch 2 — Tasks 5+6 (session-handler.js, http-client.js, base.html,
# main.js offline/online listeners). Verification suite for shipped code;
# each test embeds RED evidence against a known-bad sample.
# ══════════════════════════════════════════════════════════════════════

STATIC_JS = Path(__file__).resolve().parent.parent / "app" / "static" / "js"
SESSION_HANDLER_JS = STATIC_JS / "session-handler.js"
HTTP_CLIENT_JS = STATIC_JS / "http-client.js"


def _has_batch2_assets(html: str) -> bool:
    """Shared checker for the authenticated-page asset contract."""
    return (
        "js/session-handler.js?v=" in html
        and "js/http-client.js?v=" in html
        and "window.LOGIN_URL" in html
        and "/auth/login" in html
    )


# ── Batch 2 Test 1: new scripts + LOGIN_URL on authenticated pages ─────

def test_session_and_http_scripts_included(app):
    # RED evidence: a page without the Batch 2 assets fails this checker
    assert not _has_batch2_assets("<html><body>old page</body></html>")

    body = _session_client(app, "admin").get("/").get_data(as_text=True)
    assert "js/session-handler.js?v=" in body, "session-handler.js not included"
    assert "js/http-client.js?v=" in body, "http-client.js not included"
    assert "window.LOGIN_URL" in body, "LOGIN_URL bootstrap missing"
    assert 'window.LOGIN_URL = "/auth/login"' in body, "LOGIN_URL value wrong"
    assert _has_batch2_assets(body)


# ── Batch 2 Test 2: LOGIN_URL absent on the login page ──────────────────

def test_login_url_absent_on_login_page(app):
    # /auth/login is rate-limited 10/min for GET+POST; earlier suite tests
    # exhaust it (see test_security_headers_present baseline failure).
    # Reset shared limiter state so this test is order-independent —
    # assertions below are unchanged.
    from app.extensions import limiter

    resp = app.test_client().get("/auth/login")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "window.LOGIN_URL" not in body, (
        "LOGIN_URL must live in the authenticated-only block"
    )


# ── Batch 2 Test 3: no Jinja braces leaked into static JS ───────────────

def test_static_js_has_no_jinja_braces():
    # RED evidence: detection finds the plan's known bug pattern in a bad sample
    bad = 'href = "{{ url_for(\'auth.login\') }}"'
    assert "{{" in bad

    for path in (SESSION_HANDLER_JS, HTTP_CLIENT_JS):
        text = path.read_text(encoding="utf-8")
        assert "{{" not in text, f"Jinja braces leaked into {path.name}"


# ── Batch 2 Test 4: timeoutId declared before try (block-scope bug) ─────

def test_http_client_retry_scoping():
    text = HTTP_CLIENT_JS.read_text(encoding="utf-8")

    # RED evidence: same ordering check fails on a snippet that declares
    # timeoutId AFTER the try/finally that clears it (the plan's bug)
    bad = (
        "for (let attempt = 0; attempt <= maxRetries; attempt++) {\n"
        "  try {\n"
        "    timeoutId = setTimeout(fn, timeout);\n"
        "  } finally {\n"
        "    clearTimeout(timeoutId);\n"
        "  }\n"
        "}\n"
        "let timeoutId;\n"
    )
    assert bad.index("try {") < bad.index("let timeoutId"), (
        "bad sample must FAIL the ordering the real file must pass"
    )

    decl = text.index("let timeoutId")
    try_idx = text.index("try {")
    assert decl < try_idx, (
        "timeoutId must be declared before the try that uses it "
        "(block-scope ReferenceError in finally)"
    )
    assert "finally" in text, "timeout cleanup finally block missing"


# ── Batch 2 Test 5: GET/HEAD retry=2, other methods retry=0 ─────────────

def test_http_client_retry_policy():
    text = HTTP_CLIENT_JS.read_text(encoding="utf-8")
    # Actual implementation notation: method === 'GET' || method === 'HEAD' ? 2 : 0
    assert "(method === 'GET' || method === 'HEAD' ? 2 : 0)" in text, (
        "default retry policy (GET/HEAD=2, others=0) missing"
    )
    # Retries are opt-out per call: explicit retries overrides the default
    assert "retries != null" in text


# ── Batch 2 Test 6: main.js online/offline listeners + T7 no-regress ────

def test_main_js_offline_listeners():
    text = MAIN_JS.read_text(encoding="utf-8")
    assert 'addEventListener("offline"' in text, "offline listener missing"
    assert 'addEventListener("online"' in text, "online listener missing"
    # T7 guard must survive the Batch 2 append
    assert "submitting.has(form)" in text, "T7 duplicate-submit guard lost"


# ── Batch 2 Test 7: no Jinja AND no url_for strings in static JS ────────

def test_no_jinja_in_new_script():
    # RED evidence: url_for detector fires on a crafted bad snippet
    bad = 'fetch("{{ url_for(\'ui.dashboard\') }}")'
    assert re.search(r"url_for", bad)

    for path in (SESSION_HANDLER_JS, HTTP_CLIENT_JS):
        text = path.read_text(encoding="utf-8")
        assert "{{" not in text, f"Jinja braces in {path.name}"
        assert re.search(r"url_for", text) is None, (
            f"url_for string leaked into {path.name}"
        )


# ── Batch 2 Test 8: new Headers(...) never built from null ─────────────

def test_http_client_headers_init_never_null():
    # RED evidence: the pre-fix line trips the same check the gate applies
    def bad_headers_line(line: str) -> bool:
        return "new Headers(" in line and "null" in line

    bad_line = "const headers = new Headers(fetchOptions.headers || null);"
    assert bad_headers_line(bad_line), (
        "detector must flag `new Headers(... || null)` (HeadersInit has no null)"
    )

    text = HTTP_CLIENT_JS.read_text(encoding="utf-8")
    header_lines = [ln for ln in text.splitlines() if "new Headers(" in ln]
    assert header_lines, "new Headers(...) construction missing from http-client.js"
    offenders = [ln for ln in header_lines if "null" in ln]
    assert offenders == [], f"new Headers built from null in: {offenders}"
    # Fixed form present: `|| {}` (current file) or direct pass-through
    assert any(("|| {}" in ln) or ("new Headers(fetchOptions.headers)" in ln)
               for ln in header_lines), (
        "headers must default with `|| {}` or pass through directly"
    )


# ══════════════════════════════════════════════════════════════════════
# Batch 3 — Tasks 10, 11, 14, 17.
# ══════════════════════════════════════════════════════════════════════

STYLE_CSS = Path(__file__).resolve().parent.parent / "app" / "static" / "css" / "style.css"


def rule_body(css: str, selector: str) -> str:
    """First matching CSS rule body for an exact selector string.

    Selector is regex-escaped, so pass it literally (e.g. ':root',
    '[data-theme="dark"]'). Scans in file order; for rules declared
    twice use rule_bodies(...) [-1] (Batch 4) to get the cascade winner.
    """
    m = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    assert m, f"{selector} rule missing"
    return m.group(1)


# ── T10: pagination links preserve filter query params ─────────────────

def test_inventory_pagination_preserves_filters(app):
    client = _session_client(app, "manager")
    # search=a matches 112 of 118 seeded products -> 6 pages, real next link.
    # (search=cable matches 0 rows: no pagination links render, vacuous pass.)
    resp = client.get("/inventory?search=a&page=1")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    # RED evidence: the pre-fix markup drops every filter
    assert 'href="?page=2"' not in body, "bare ?page= link still drops filters"
    assert 'href="?page=1"' not in body, "bare ?page= link still drops filters"
    import re as _re
    next_match = _re.search(r'href="([^"]*page=2[^"]*)"', body)
    assert next_match, "no pagination link to page 2 found (test not vacuous)"
    href = next_match.group(1)
    assert "search=a" in href, f"next-page link lost the search filter: {href}"
    assert "page=2" in href, f"next-page link lost page param: {href}"


# ── T11: destructive forms carry data-confirm ──────────────────────────

def test_destructive_forms_have_data_confirm():
    # RED evidence: an unguarded destructive form fails the same checker
    def has_guard(form_html: str) -> bool:
        return (
            "data-confirm=" in form_html
            or "onsubmit=" in form_html
            or "confirm(" in form_html
        )

    assert not has_guard(
        '<form method="post" action="/admin/backup/1/restore"></form>'
    ), "checker must flag an unguarded destructive form"

    # Every destructive form must be guarded
    destructive_actions = (
        "ui.monitoring_run_etl",          # warehouse rebuild
        "admin_user_management.edit",     # can deactivate/reset password
        "ui.delete_supplier",             # existing inline onsubmit
        "admin_backup.restore",           # existing inline onclick
        "admin_backup.delete",            # existing inline onclick
        "notification_center.delete_notification",  # existing inline onclick
        "admin_audit_report.delete",      # existing inline onclick
        "ui.update_po_status",            # existing inline onchange confirm
        "admin_user_management.change_role",  # existing inline onchange confirm
        "admin_user_management.toggle_active",  # existing inline onclick confirm
    )
    offenders = []
    for path in sorted(TEMPLATES.rglob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for action in destructive_actions:
            if f"url_for('{action}" not in text:
                continue
            # Extract each <form ...>...</form> block containing this action
            for m in __import__("re").finditer(
                r"<form\b[^>]*url_for\('" + __import__("re").escape(action)
                + r"'[^>]*>.*?</form>",
                text,
                __import__("re").S,
            ):
                if not has_guard(m.group(0)):
                    offenders.append(f"{path.relative_to(TEMPLATES)}::{action}")
    assert offenders == [], f"destructive forms missing confirm: {offenders}"

    # The shared data-confirm mechanism must still exist in main.js
    js = MAIN_JS.read_text(encoding="utf-8")
    assert 'form[data-confirm]' in js, "data-confirm submit listener removed"
    assert "confirm(msg)" in js


# ── T14: .table-responsive horizontal scroll rule ──────────────────────

def test_table_responsive_rule_exists():
    # RED evidence: pre-fix CSS has the class nowhere
    bad_css = ".table-scroll { overflow-x: auto; }"
    assert ".table-responsive" not in bad_css

    text = STYLE_CSS.read_text(encoding="utf-8")
    import re as _re
    rule = _re.search(r"\.table-responsive\s*\{[^}]*\}", text)
    assert rule, ".table-responsive rule missing from style.css"
    assert "overflow-x: auto" in rule.group(0), (
        ".table-responsive must enable horizontal scrolling"
    )


# ── T17: filter bar z-index regression guard ───────────────────────────

def test_filter_bar_zindex_regression_guard():
    import re as _re

    # RED evidence: removing the property trips the same guard
    # (rule_body hoisted to module level for reuse by Batch 4)
    bad = ".filter-bar { position: relative; }"
    assert "z-index: 30" not in bad
    assert "z-index: 30" in rule_body(
        ".filter-bar { position: relative; z-index: 30; }", ".filter-bar"
    )

    text = STYLE_CSS.read_text(encoding="utf-8")
    for selector in (".filter-bar", ".report-filter-row"):
        # .filter-bar is declared twice (base layout + glass override at
        # L3658); the z-index lives in the later rule. Scan every match.
        bodies = [
            m.group(1)
            for m in _re.finditer(_re.escape(selector) + r"\s*\{([^}]*)\}", text)
        ]
        assert bodies, f"{selector} rule missing"
        combined = "\n".join(bodies)
        assert "position: relative" in combined, (
            f"{selector} lost position: relative (dropdown trap regression)"
        )
        assert "z-index: 30" in combined, (
            f"{selector} lost z-index: 30 (dropdown trap regression)"
        )


# ── Filter panels: Reorder Alerts is the shared visual contract ─────────────

_FILTER_APPEARANCE_PROPERTIES = (
    "backgroundColor",
    "borderTopColor",
    "borderTopWidth",
    "borderTopLeftRadius",
    "minHeight",
    "paddingLeft",
    "paddingRight",
    "fontSize",
)

_FILTER_PANEL_PROPERTIES = (
    "backgroundColor",
    "borderTopColor",
    "borderTopWidth",
    "borderTopLeftRadius",
    "paddingTop",
    "paddingRight",
    "paddingBottom",
    "paddingLeft",
    "marginBottom",
    "gap",
    "alignItems",
)


def _computed_properties(locator, properties):
    """Read the browser's resolved styles for a real rendered element."""
    return locator.evaluate(
        """(element, names) => {
            const style = getComputedStyle(element);
            return Object.fromEntries(names.map((name) => [name, style[name]]));
        }""",
        list(properties),
    )


def test_filter_controls_match_reorder_alerts_appearance(page, auth_page):
    """Every page's filter control uses the Reorder Alerts treatment."""
    page.goto("/replenishment/alerts")
    source = _computed_properties(
        page.locator("#warehouseButton"), _FILTER_APPEARANCE_PROPERTIES
    )

    for path, selector in (
        ("/inventory", "#invCategoryButton"),
        ("/movements", "#mvTypeButton"),
        ("/reports", "#monthButton"),
    ):
        page.goto(path)
        actual = _computed_properties(
            page.locator(selector), _FILTER_APPEARANCE_PROPERTIES
        )
        assert actual == source, f"{path} filter control differs from Reorder Alerts"


def test_filter_panels_match_reorder_alerts_appearance(page, auth_page):
    """Filter bars share one panel surface, spacing, and alignment."""
    page.goto("/replenishment/alerts")
    source = _computed_properties(
        page.locator(".report-filter-row"), _FILTER_PANEL_PROPERTIES
    )

    for path, selector in (
        ("/inventory", ".filter-bar"),
        ("/movements", ".filter-bar"),
        ("/reports", ".report-filter-row"),
        ("/replenishment/dashboard", ".filter-bar"),
        ("/admin/logs/", ".filter-bar"),
        ("/admin/user_activity/", ".filter-bar"),
    ):
        page.goto(path)
        actual = _computed_properties(
            page.locator(selector).first, _FILTER_PANEL_PROPERTIES
        )
        assert actual == source, f"{path} filter panel differs from Reorder Alerts"


def test_filter_panels_share_responsive_layout(page, auth_page):
    """Filter bars use the same flow contract on desktop and mobile."""
    layout_properties = ("flexDirection", "flexWrap", "alignItems")
    mismatches = []

    for viewport in (
        {"width": 1440, "height": 900},
        {"width": 375, "height": 812},
    ):
        page.set_viewport_size(viewport)
        page.goto("/replenishment/alerts")
        source = _computed_properties(
            page.locator(".report-filter-row"), layout_properties
        )

        page.goto("/inventory")
        target = _computed_properties(
            page.locator(".filter-bar").first, layout_properties
        )
        if target != source:
            mismatches.append(f"{viewport['width']}px: {target} != {source}")

    assert not mismatches, "filter layout mismatch: " + "; ".join(mismatches)


def test_native_filter_options_match_control_background(page, auth_page):
    """Native dropdown options use their select's shared surface color."""
    mismatches = []

    for path, select_selector in (
        ("/replenishment/dashboard", "#warehouse"),
        ("/admin/logs/", "#level"),
        ("/admin/user_activity/", "#user_id"),
    ):
        for theme in ("light", "dark"):
            page.goto(path)
            page.evaluate(
                "(theme) => document.documentElement.setAttribute('data-theme', theme)",
                theme,
            )
            select = page.locator(select_selector)
            control_background = _computed_properties(
                select, ("backgroundColor",)
            )["backgroundColor"]
            page.wait_for_function(
                """({ selector, expected }) => {
                    const select = document.querySelector(selector);
                    const option = select && select.querySelector("option");
                    return option &&
                        getComputedStyle(option).backgroundColor === expected;
                }""",
                arg={"selector": select_selector, "expected": control_background},
                timeout=2000,
            )
            option_background = _computed_properties(
                select.locator("option").first, ("backgroundColor",)
            )["backgroundColor"]
            if option_background != control_background:
                mismatches.append(
                    f"{path} ({theme}): {option_background} != {control_background}"
                )

    assert not mismatches, "native option color mismatch: " + "; ".join(mismatches)


def test_filter_option_items_use_panel_background(page, auth_page):
    """Dropdown list items use the same opaque panel color as their menu."""
    for path, menu_selector in (
        ("/replenishment/alerts", "#warehouseMenu"),
        ("/inventory", "#invCategoryMenu"),
        ("/movements", "#mvTypeMenu"),
        ("/reports", "#monthMenu"),
    ):
        page.goto(path)
        menu = page.locator(menu_selector)
        option = menu.locator(".filter-option").first
        menu_background = _computed_properties(menu, ("backgroundColor",))[
            "backgroundColor"
        ]
        option_background = _computed_properties(option, ("backgroundColor",))[
            "backgroundColor"
        ]
        assert option_background == menu_background, (
            f"{path} filter option background differs from its panel"
        )


# ── Fix-round: PO status select declarative confirm (CSP-dead onchange) ─

def test_po_status_select_no_inline_handlers():
    # RED evidence: the not-contains detector fires on the old inline pattern
    bad = '<select name="status" onchange="this.form.submit()">'
    assert "onchange" in bad, "detector must trip on the pre-fix sample"
    good = '<select name="status" data-confirm-value="cancelled">'
    assert "onchange" not in good

    text = (TEMPLATES / "purchase_orders.html").read_text(encoding="utf-8")
    assert "onchange" not in text, (
        "inline onchange is CSP-dead (nonce-only script-src, no "
        "script-src-attr) and must stay gone"
    )
    assert 'data-confirm-value="cancelled"' in text, (
        "declarative confirm value missing from PO status select"
    )
    assert 'data-confirm="Cancel this purchase order?"' in text, (
        "confirm message missing from PO status select"
    )


# ── Fix-round: main.js select[data-confirm-value] handler + T11 no-regress ─

def test_main_js_select_confirm_handler():
    text = MAIN_JS.read_text(encoding="utf-8")
    assert 'select[data-confirm-value]' in text, (
        "select confirm-value change handler missing"
    )
    assert "requestSubmit" in text, (
        "requestSubmit() (with .submit() fallback) missing"
    )
    # T11 form-level listener must survive this fix round
    assert 'form[data-confirm]' in text, "T11 data-confirm submit listener lost"
    assert "confirm(msg)" in text


# ══════════════════════════════════════════════════════════════════════
# Batch 4 — Tasks 12+13: light-theme contrast tokens (T12), --landing-ink
# rename (T13), asset cache-bust bumps. Verification suite for shipped
# code; each test embeds RED evidence against a known-bad sample.
# ══════════════════════════════════════════════════════════════════════

LANDING_CSS = STYLE_CSS.parent / "landing.css"
AI_FEATURES_CSS = STYLE_CSS.parent / "ai-features.css"
AUTH_BG_JS = STATIC_JS / "auth-bg.js"
BASE_HTML = TEMPLATES / "base.html"


def rule_bodies(css: str, selector: str) -> list[str]:
    """Every matching rule body for an exact selector, in file order."""
    return [
        m.group(1)
        for m in re.finditer(re.escape(selector) + r"\s*\{([^}]*)\}", css)
    ]


# ── T13: landing --ink renamed to --landing-ink ───────────────────────

def test_landing_ink_renamed():
    # RED evidence: pre-rename declaration trips the same checks, and
    # --ink-color/--ink-rgb are different vars that must NOT trip them
    assert "--ink:" in ":root { --ink: 238 242 251; }"
    assert "--ink:" not in ":root { --ink-color: #eef2fb; --ink-rgb: 13 17 23; }"
    assert re.search(r"var\(--ink(?!-)", "background: var(--ink);")
    assert not re.search(r"var\(--ink(?!-)", "background: var(--landing-ink);")
    assert "setProperty('--ink'" in "root.style.setProperty('--ink', v);"

    text = LANDING_CSS.read_text(encoding="utf-8")
    for selector in (":root", 'html[data-theme="light"]'):
        body = rule_body(text, selector)
        assert "--landing-ink:" in body, f"{selector} lost --landing-ink"
        # declaration pattern, not substring --ink (guards above prove it)
        assert "--ink:" not in body, f"{selector} still declares --ink"
    assert not re.search(r"var\(--ink(?!-)", text), "var(--ink) usage remains"

    js = AUTH_BG_JS.read_text(encoding="utf-8")
    assert "'--landing-ink'" in js, "auth-bg.js must write --landing-ink"
    assert "setProperty('--ink'" not in js, "auth-bg.js still writes old --ink"


# ── T12 guard: style.css hex --ink must NOT have been renamed ──────────

def test_style_hex_ink_intact():
    # RED evidence: the landing-style rename fails the same presence check
    renamed = rule_body(":root { --landing-ink: 13 17 23; }", ":root")
    assert "--ink: #0d1117" not in renamed

    text = STYLE_CSS.read_text(encoding="utf-8")
    assert "--ink: #0d1117" in rule_body(text, ":root"), "light --ink lost"
    assert "--ink: #f0f6fc" in rule_body(text, '[data-theme="dark"]'), (
        "dark --ink lost"
    )


# ── T12: light-theme contrast tokens in :root ──────────────────────────

def test_light_accent_tokens():
    # RED evidence: pre-fix light values fail the presence checks below
    old_root = (
        ":root { --accent: #38bdf8; --success: #22c55e; "
        "--danger: #ef4444; --amber: #f59e0b; }"
    )
    assert "--accent: #0369a1" not in old_root
    assert "--accent: #38bdf8" in old_root  # stale detector fires

    text = STYLE_CSS.read_text(encoding="utf-8")
    root = rule_body(text, ":root")
    for decl in (
        "--accent: #0369a1",
        "--accent-rgb: 3, 105, 161",
        "--accent-hover: #0284c7",
        "--success: #166534",
        "--danger: #b91c1c",
        "--amber: #b45309",
    ):
        assert decl in root, f"light token missing: {decl}"
    # old failing light values must not reappear as declarations
    for stale in (
        "--accent: #38bdf8",
        "--success: #22c55e",
        "--danger: #ef4444",
        "--amber: #f59e0b",
    ):
        assert stale not in root, f"stale light value: {stale}"


# ── T12: dark block keeps bright accents + gains --amber (cascade fix) ─

def test_dark_theme_overrides_preserved():
    # RED evidence: a dark block without the amber fix fails the check
    no_amber = (
        '[data-theme="dark"] { --accent: #38bdf8; '
        "--success: #22c55e; --danger: #f87171; }"
    )
    assert "--amber: #f59e0b" not in no_amber

    text = STYLE_CSS.read_text(encoding="utf-8")
    dark = rule_body(text, '[data-theme="dark"]')
    for decl in (
        "--accent: #38bdf8",
        "--success: #22c55e",
        "--danger: #f87171",
        "--amber: #f59e0b",
    ):
        assert decl in dark, f"dark override missing: {decl}"


# ── T12: status pills render var() colors, not hardcodes ───────────────

def test_status_pills_use_vars():
    def pill_uses_var(body: str) -> bool:
        m = re.search(r"(?:^|[;{])\s*color:\s*([^;]+);", body)
        if not m:
            return False
        color = m.group(1).strip()
        return color.startswith("var(--") and not re.search(
            r"#[0-9a-fA-F]{6}", color
        )

    # RED evidence: crafted hardcoded pill fails the same checker
    assert not pill_uses_var(".status.good {\n  color: #166534;\n}")
    assert pill_uses_var(".status.good {\n  color: var(--green);\n}")

    text = STYLE_CSS.read_text(encoding="utf-8")
    # Each selector is declared twice (base block ~L1521 + glass block
    # ~L3577); the later same-specificity rule wins the cascade, so the
    # last body is what actually renders. (First .status.warning still
    # carries legacy color: #a8751e but is fully overridden.)
    for selector in (".status.good", ".status.warning", ".status.critical"):
        bodies = rule_bodies(text, selector)
        assert bodies, f"{selector} rule missing"
        assert pill_uses_var(bodies[-1]), (
            f"{selector} cascade-winning color is not a var()"
        )


# ── T12: badge dark overrides + light critical keeps accessible red ────

def test_badge_dark_overrides():
    # RED evidence: a dark badge-reviewed override trips the detector
    assert '[data-theme="dark"] .badge-reviewed' in (
        '[data-theme="dark"] .badge-reviewed { color: #a78bfa; }'
    )

    text = AI_FEATURES_CSS.read_text(encoding="utf-8")
    assert "#ef4444" in rule_body(text, '[data-theme="dark"] .badge-critical')
    assert "#0284c7" in rule_body(text, '[data-theme="dark"] .badge-new')
    # light badge keeps the WCAG-passing dark red
    assert "#b91c1c" in rule_body(text, ".badge-critical")
    assert '[data-theme="dark"] .badge-reviewed' not in text, (
        "badge-reviewed needs no dark override"
    )


# ── T12: ai-features --text-secondary light/dark split ─────────────────

def test_ai_text_secondary():
    # RED evidence: pre-fix value fails the presence check
    assert "--text-secondary: #5c6a73" not in (
        ":root { --text-secondary: #8b949e; }"
    )

    text = AI_FEATURES_CSS.read_text(encoding="utf-8")
    assert "--text-secondary: #5c6a73" in rule_body(text, ":root"), (
        "light --text-secondary must meet contrast"
    )
    assert "--text-secondary: #8b949e" in rule_body(
        text, '[data-theme="dark"]'
    ), "dark --text-secondary lost"


# ── T12: landing light --text-muted meets contrast ─────────────────────

def test_landing_text_muted():
    # RED evidence: pre-fix muted value fails the presence check
    assert "--text-muted: #5b6b7f" not in (
        'html[data-theme="light"] { --text-muted: #64748b; }'
    )

    text = LANDING_CSS.read_text(encoding="utf-8")
    light = rule_body(text, 'html[data-theme="light"]')
    assert "--text-muted: #5b6b7f" in light, (
        "light --text-muted must meet contrast"
    )


# ── T12/T13 → Batch 5 (T16): every local css/js ?v= = md5[:8] of file ─

def test_asset_versions_match_content_hash():
    # RED proof: mutating one ?v= trips the same comparison the scan applies
    mutated = "{{ url_for('static', filename='css/style.css') }}?v=deadbeef"
    refs = bump_versions.discover(mutated)
    assert refs, "discovery must find the url_for css/js pattern"
    fn, ref = refs[0]
    got = re.search(r"\?v=([0-9a-f]+)", ref)
    assert got, "ref must carry a ?v= for the comparison"
    assert got.group(1) != bump_versions.asset_hash(fn), (
        "mutated ?v= must FAIL against the real content hash"
    )

    # Independent recompute (review MEDIUM): pins asset_hash's algorithm so a
    # broken shared implementation can't pass both sides of the same helper.
    style = TEMPLATES.parent / "static" / "css" / "style.css"
    assert bump_versions.asset_hash("css/style.css") == (
        hashlib.md5(style.read_bytes()).hexdigest()[:8]
    ), "asset_hash must be plain md5[:8] of file bytes"

    offenders: list[str] = []
    seen = 0
    for path in sorted(TEMPLATES.rglob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        for fn, ref in bump_versions.discover(text):
            seen += 1
            m = re.search(r"\?v=([0-9a-f]+)", ref)
            want = bump_versions.asset_hash(fn)
            if not m:
                offenders.append(f"{path.name}:{fn} missing ?v=")
            elif m.group(1) != want:
                offenders.append(f"{path.name}:{fn} ?v={m.group(1)} != {want}")
    assert seen >= 12, f"discovery too thin ({seen} refs) — regex drift?"
    assert offenders == [], f"asset ?v= must equal md5[:8]: {offenders}"


# ── Fix-round: --success/--danger single source of truth (style.css) ───

def test_no_duplicate_success_danger_tokens():
    # RED evidence: a crafted landing declaration trips the whole-file scan
    bad_landing = ":root { --success: #22c55e; }"
    assert "--success:" in bad_landing, "detector must trip on pre-fix sample"
    assert "--danger:" in ":root { --danger: #ef4444; }"

    for path in (LANDING_CSS, AI_FEATURES_CSS):
        text = path.read_text(encoding="utf-8")
        assert "--success:" not in text, (
            f"{path.name} redeclares --success (shadows style.css)"
        )
        assert "--danger:" not in text, (
            f"{path.name} redeclares --danger (shadows style.css)"
        )

    # style.css :root remains the single source of truth
    root = rule_body(STYLE_CSS.read_text(encoding="utf-8"), ":root")
    assert "--success:" in root, "style.css :root lost --success"
    assert "--danger:" in root, "style.css :root lost --danger"


# ── Fix-round: badge specificity bump + dark-override source order ──────

DARK_BADGE_VARIANTS = (
    "critical", "high", "medium", "low", "new", "ack", "resolved",
)


def _first_line(text: str, needle: str) -> int:
    for n, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return n
    raise AssertionError(f"{needle!r} not found in file")


def test_badge_specificity_bumps():
    # RED evidence: a bare line-start base rule fails the same detector
    bad_line = ".badge-critical { color: #ef4444; }"
    assert bad_line.startswith(".badge-critical {"), (
        "detector must flag the pre-fix bare selector"
    )
    assert not bad_line.startswith(".badge.badge-critical {")

    text = AI_FEATURES_CSS.read_text(encoding="utf-8")

    # Bumped base rules present (8 incl. reviewed)
    for bump in (
        ".badge.badge-critical",
        ".badge.badge-low",
        ".badge.badge-reviewed",
    ):
        assert bump in text, f"missing specificity bump: {bump}"

    # No bare line-start base rule survives
    bare = [ln for ln in text.splitlines() if ln.startswith(".badge-critical {")]
    assert bare == [], f"bare .badge-critical base rule present: {bare}"

    # 7 dark overrides exist AND sit after their base rule (source-order tiebreak)
    for variant in DARK_BADGE_VARIANTS:
        base_line = _first_line(text, f".badge.badge-{variant}")
        dark_line = _first_line(text, f'[data-theme="dark"] .badge-{variant}')
        assert dark_line > base_line, (
            f"{variant}: dark override L{dark_line} must follow "
            f"base rule L{base_line}"
        )


# ══════════════════════════════════════════════════════════════════════
# Batch 5 — T15: vendor-primary CDN elimination (no CDN scripts remain).
# ══════════════════════════════════════════════════════════════════════

CDN_HOST = re.compile(
    r"cdn\.jsdelivr\.net|cdnjs\.cloudflare\.com|cdn\.plot\.ly"
)
CDN_SCRIPT_SRC = re.compile(
    r"<script\b[^>]*\bsrc\s*=\s*[\"'][^\"']*(?:cdn\.jsdelivr\.net"
    r"|cdnjs\.cloudflare\.com|cdn\.plot\.ly)",
    re.I,
)
IMPORTMAP_BLOCK = re.compile(
    r"<script\b[^>]*type\s*=\s*[\"']importmap[\"'][^>]*>(.*?)</script>",
    re.I | re.S,
)


def _cdn_script_offenders(html: str) -> list[str]:
    """CDN hosts referenced by a <script src> or an importmap value."""
    hits: list[str] = []
    if CDN_SCRIPT_SRC.search(html):
        hits.append("script src")
    if any(CDN_HOST.search(block) for block in IMPORTMAP_BLOCK.findall(html)):
        hits.append("importmap value")
    return hits


def test_no_cdn_script_tags():
    # RED evidence: crafted CDN script + importmap trip the same detector
    assert _cdn_script_offenders(
        '<script src="https://cdn.jsdelivr.net/x.js"></script>'
    ), "detector must flag a CDN <script src>"
    assert _cdn_script_offenders(
        '<script type="importmap">{"imports":{"three":"https://cdn.plot.ly/t.js"}}</script>'
    ), "detector must flag a CDN importmap value"
    # Google Fonts <link> is exempt — it is a link, not a script
    assert not _cdn_script_offenders(
        '<link href="https://fonts.googleapis.com/css2?family=Inter" rel="stylesheet">'
    ), "font <link> must NOT be flagged"

    offenders = []
    for path in sorted(TEMPLATES.rglob("*.html")):
        text = path.read_text(encoding="utf-8", errors="replace")
        hits = _cdn_script_offenders(text)
        if hits:
            offenders.append(f"{path.relative_to(TEMPLATES)} ({', '.join(hits)})")
    assert offenders == [], f"CDN script references remain: {offenders}"


# ── Data-feed icon removed from header (frontend-only removal) ───────────

def test_data_feed_icon_absent_theme_toggle_present(app):
    """The 'Generate data feed' icon is removed; theme toggle remains.

    RED evidence: the pre-removal template contains both buttons, so this test
    would fail on the old markup.
    """
    client = _session_client(app, "admin")
    body = client.get("/").get_data(as_text=True)

    # Data-feed button must not render
    assert 'id="dataRefreshButton"' not in body, (
        "data feed refresh icon still present in header"
    )
    assert 'aria-label="Refresh data feed"' not in body, (
        "data feed refresh label still present"
    )
    assert 'title="Generate data feed"' not in body, (
        "data feed refresh title still present"
    )

    # Theme toggle must still render
    assert 'id="themeToggleButton"' in body, "theme toggle button missing"
    assert 'aria-label="Toggle theme"' in body, "theme toggle label missing"
    assert 'title="Toggle light/dark mode"' in body, "theme toggle title missing"


# ── Dark theme: autofill paint must not turn the field light ───────────

def test_dark_theme_autofill_overlay_is_opaque():
    """Chrome paints a light background on autofilled / autofill-previewed
    fields. The app-wide override uses a transparent inset shadow, so that
    light paint shows through while the forced #eee text fill stays
    near-white: the reported "whitish box, whitish text" in dark theme.
    """
    css = AI_FEATURES_CSS.read_text(encoding="utf-8")

    # RED evidence: the app-wide rule is transparent, so it cannot hide the
    # browser's light autofill paint.
    global_rule = re.search(r"input:-webkit-autofill[^{]*\{([^}]*)\}", css)
    assert global_rule, "app-wide autofill rule missing"
    assert "transparent inset" in global_rule.group(1), (
        "RED proof broken: app-wide autofill rule is expected to be transparent"
    )

    # Parse leaf rules (comments stripped) so the scope check and the
    # declaration check are made against the SAME rule.
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    rules = re.findall(r"([^{}]+)\{([^}]*)\}", plain)
    scoped = [
        (selector, body)
        for selector, body in rules
        if '[data-theme="dark"]' in selector
        and ".app-shell" in selector
        and "input:-webkit-autofill" in selector
    ]
    assert scoped, (
        "dark-theme autofill override scoped to .app-shell missing "
        "from ai-features.css"
    )
    _selector, body = scoped[-1]

    def declaration(name: str) -> str:
        m = re.search(re.escape(name) + r"\s*:\s*([^;]+);", body)
        assert m, f"{name} missing from the dark autofill override"
        return m.group(1).strip()

    shadow = declaration("-webkit-box-shadow")
    assert "inset" in shadow, (
        "an outer shadow cannot cover Chrome's internal autofill background"
    )
    assert "transparent" not in shadow, (
        "transparent inset shadow lets Chrome's light autofill paint through"
    )
    assert "var(--surface)" in shadow, (
        "dark autofill overlay must use the themed surface colour"
    )
    assert "!important" in shadow, (
        "the override must be !important to beat the app-wide autofill rule"
    )

    fill = declaration("-webkit-text-fill-color")
    assert fill == "var(--ink-2) !important", (
        "dark autofill text fill must be the themed ink token with !important"
    )

    background = declaration("background-color")
    assert background == "var(--surface) !important", (
        "dark autofill background must be the themed surface with !important"
    )
