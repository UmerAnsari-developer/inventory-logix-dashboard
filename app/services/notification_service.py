"""Notification service — real-time monitoring and alert generation."""
from __future__ import annotations

from ..database import get_cursor
from ..repositories import NotificationRepository
from ..utils.cache import global_cache


def _admin_manager_ids() -> list[int]:
    with get_cursor() as cur:
        cur.execute("SELECT id FROM users WHERE role IN ('admin','manager') AND is_active = TRUE")
        return [r["id"] for r in cur.fetchall()]


def _bulk_create(user_ids: list[int], title: str, message: str, icon: str, link: str | None) -> int:
    """Insert one notification per user in a single round-trip with dedup.
    Returns the number of rows actually inserted (respecting dedup)."""
    if not user_ids:
        return 0
    import hashlib
    dedup = hashlib.sha256(f"{title}:{message}:{link}".encode()).hexdigest()[:32]
    
    # Build a single INSERT with multiple VALUES for proper ON CONFLICT handling
    placeholders = ", ".join(["(%s,%s,%s,%s,%s,%s)"] * len(user_ids))
    params = []
    for uid in user_ids:
        params.extend([uid, title, message, icon, link, dedup])
    
    sql = f"""
        INSERT INTO notifications (user_id, title, message, icon, link, dedup_key)
        VALUES {placeholders}
        ON CONFLICT (user_id, dedup_key) WHERE dedup_key IS NOT NULL DO NOTHING
    """
    with get_cursor(commit=True) as cur:
        cur.execute(sql, params)
        return cur.rowcount


def clear_stale_notifications() -> int:
    """Delete notifications older than 30 days."""
    with get_cursor(commit=True) as cur:
        cur.execute("DELETE FROM notifications WHERE created_at < NOW() - INTERVAL '30 days'")
        return cur.rowcount


def check_reorder_alerts() -> int:
    """Check products below reorder point. Batch-creates notifications."""
    with get_cursor() as cur:
        cur.execute(
            """SELECT sku, name, current_stock, reorder_point, warehouse
               FROM products
               WHERE current_stock <= reorder_point AND on_order <= 0"""
        )
        low_items = [dict(r) for r in cur.fetchall()]

    if not low_items:
        return 0

    users = _admin_manager_ids()
    if not users:
        return 0

    count = 0
    for item in low_items:
        title = f"Reorder: {item['sku']}"
        msg = f"{item['name']} ({item['sku']}) — stock {item['current_stock']}, reorder at {item['reorder_point']}."
        icon = "&#9888;" if item["current_stock"] == 0 else "&#9650;"
        count += _bulk_create(users, title, msg, icon, f"/inventory?search={item['sku']}")
    return count


def check_out_of_stock() -> int:
    """Check products at zero stock."""
    with get_cursor() as cur:
        cur.execute("SELECT sku, name, warehouse FROM products WHERE current_stock = 0")
        items = [dict(r) for r in cur.fetchall()]

    if not items:
        return 0

    users = _admin_manager_ids()
    if not users:
        return 0

    count = 0
    for item in items:
        title = f"Out of stock: {item['sku']}"
        msg = f"{item['name']} ({item['sku']}) in {item['warehouse']} is out of stock."
        count += _bulk_create(users, title, msg, "&#9888;", f"/inventory?search={item['sku']}")
    return count


def notify_movement(sku: str, product_name: str, movement_type: str, qty: int, warehouse: str) -> None:
    direction = "OUT" if movement_type == "OUT" else "IN"
    icon = "&#8595;" if direction == "OUT" else "&#8593;"
    title = f"Movement {direction}: {sku}"
    message = f"{qty}x {product_name} ({sku}) moved {direction} in {warehouse}."
    _bulk_create(_admin_manager_ids(), title, message, icon, f"/inventory?search={sku}")


def notify_po_status(po_number: str, status: str, supplier_name: str) -> None:
    icons = {"approved": "&#10003;", "in_transit": "&#9992;", "received": "&#10004;", "draft": "&#9998;"}
    title = f"PO {status.replace('_', ' ').title()}: {po_number}"
    message = f"PO {po_number} ({supplier_name}) is now {status.replace('_', ' ')}."
    _bulk_create(_admin_manager_ids(), title, message, icons.get(status, "&#9675;"), "/purchase-orders")


def run_monitoring_checks() -> dict:
    """Run checks at most once per 10 minutes (global_cache TTL).

    F6: single-flight via get_or_set so concurrent cold callers cannot both
    pass the old check-then-act guard and double-fire the checks.
    """

    def _run_checks() -> dict:
        clear_stale_notifications()
        return {
            "reorder": check_reorder_alerts(),
            "out_of_stock": check_out_of_stock(),
        }

    return global_cache.get_or_set("notif_monitor_last", _run_checks)
