"""Navigation performance contracts (NW-4/NW-5).

Each test pins one change from Fix/Audit_Features/Navigation_Performance:
versioned static assets cache for a year, authenticated pages stop pulling
Three.js, the per-request cache warm-up is gone, session validation is one
round trip, and the Movement Ledger filter lists are cached.
"""
from __future__ import annotations

from unittest.mock import MagicMock, patch

from tests.test_frontend_mitigations import _session_client


def test_versioned_static_assets_are_immutable(app):
    resp = app.test_client().get("/static/css/style.css?v=deadbeef")
    assert resp.status_code == 200
    cache = resp.headers.get("Cache-Control", "")
    assert "max-age=31536000" in cache
    assert "immutable" in cache
    assert "no-cache" not in cache


def test_unversioned_static_assets_still_revalidate(app):
    resp = app.test_client().get("/static/css/style.css")
    assert resp.status_code == 200
    assert "no-cache" in resp.headers.get("Cache-Control", "")


def test_authenticated_pages_skip_three_js(app):
    body = _session_client(app, "viewer").get("/inventory").get_data(as_text=True)
    assert "three.module.js" not in body, "authenticated page still loads Three.js"
    assert "auth-bg.js" not in body, "authenticated page still loads auth-bg.js"


def test_auth_pages_keep_three_js(app):
    body = app.test_client().get("/auth/login").get_data(as_text=True)
    assert "three.module.js" in body
    assert "auth-bg.js" in body


def test_authenticated_request_skips_cache_warmup(app):
    from app.utils.cache import dashboard_cache, eoq_cache, products_cache

    dashboard_cache.clear()
    eoq_cache.clear()
    products_cache.invalidate("")

    resp = _session_client(app, "viewer").get("/inventory")
    assert resp.status_code == 200
    assert dashboard_cache.stats()["entries"] == 0, "dashboard snapshot warmed per request"
    assert eoq_cache.stats()["entries"] == 0, "EOQ table warmed per request"
    assert products_cache.get("products:all") is None, "all-products list warmed per request"


def test_user_lookup_with_session_is_single_round_trip(app):
    from app.repositories import UserRepository

    with app.app_context():
        with patch("app.repositories.user_repo.get_cursor") as mock_get_cursor:
            cur = MagicMock()
            mock_get_cursor.return_value.__enter__.return_value = cur
            cur.fetchone.return_value = {
                "id": 1,
                "username": "admin",
                "is_active": True,
                "session_active": True,
            }

            user = UserRepository.find_by_id_with_session(1, "token")

            assert cur.execute.call_count == 1
            assert "user_sessions" in str(cur.execute.call_args)
            assert user.session_active is True


def test_revoked_session_cookie_is_rejected(app):
    client = _session_client(app, "viewer")
    with client.session_transaction() as sess:
        sess["session_token"] = "definitely-not-an-active-session"

    resp = client.get("/inventory")
    assert resp.status_code == 302
    assert "/auth/login" in resp.headers["Location"]


def test_movement_filter_lists_are_cached(app):
    from app.utils.cache import products_cache, users_cache

    products_cache.invalidate("movement_filter")
    users_cache.invalidate("movement_filter")
    client = _session_client(app, "viewer")

    assert client.get("/movements").status_code == 200
    assert products_cache.get("movement_filter_products") is not None
    assert users_cache.get("movement_filter_users") is not None

    before = products_cache.stats()["hits"] + users_cache.stats()["hits"]
    assert client.get("/movements").status_code == 200
    after = products_cache.stats()["hits"] + users_cache.stats()["hits"]
    assert after >= before + 2, "second navigation re-queried the filter lists"
