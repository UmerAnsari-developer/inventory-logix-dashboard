"""Batch 5 smoke contracts for authenticated warehouse/reporting surfaces."""
from __future__ import annotations

import pytest

from tests.test_frontend_mitigations import _session_client


@pytest.mark.parametrize("path", [
    "/warehouses",
    "/reports",
    "/monitoring",
    "/notifications",
    "/eoq-calculator",
    "/help",
    "/settings",
])
def test_authenticated_surfaces_render(app, path):
    """Each operational page renders for an admin without a server error."""
    resp = _session_client(app, "admin").get(path)
    assert resp.status_code == 200
    assert b"Traceback" not in resp.data
