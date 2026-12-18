"""Product service — orchestrates the product repository with validation."""
from __future__ import annotations

from ..repositories import ProductRepository
from ..security.validators import (
    ValidationError,
    parse_int,
    validate_positive_number,
    validate_sku,
    validate_string_length,
)

# DB column ceilings (schema.sql): NUMERIC(12,2) and INTEGER.
MAX_NUMERIC_12_2 = 9_999_999_999.99
MAX_INT = 2_147_483_647


class ProductError(ValueError):
    pass


class ProductService:
    @staticmethod
    def list_products(**kwargs):
        page = max(1, int(kwargs.get("page", 1)))
        per_page = min(100, max(5, int(kwargs.get("per_page", 20))))
        offset = (page - 1) * per_page
        rows, total = ProductRepository.list(
            search=kwargs.get("search", "").strip(),
            category=kwargs.get("category", "").strip(),
            warehouse=kwargs.get("warehouse", "").strip(),
            status=kwargs.get("stock_status", "").strip(),
            limit=per_page,
            offset=offset,
        )
        pages = (total + per_page - 1) // per_page
        return {
            "rows": rows,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "pages": pages,
                "has_prev": page > 1,
                "has_next": page * per_page < total,
                "prev_num": page - 1,
                "next_num": page + 1,
            },
        }

    @staticmethod
    def validate_payload(payload: dict, *, is_update: bool = False) -> dict:
        try:
            raw_sku = payload.get("sku")
            if raw_sku:
                payload["sku"] = validate_sku(raw_sku)
            else:
                payload["sku"] = raw_sku
            payload["name"] = validate_string_length(payload.get("name", ""), "Name", 2, 150)
            payload["category"] = (payload.get("category") or "").strip() or None
            if payload["category"] and len(payload["category"]) > 80:
                raise ValidationError("Category must be at most 80 characters.")
            payload["warehouse"] = (payload.get("warehouse") or "").strip()
            if not payload["warehouse"]:
                raise ValidationError("Warehouse is required.")
            if len(payload["warehouse"]) > 80:
                raise ValidationError("Warehouse must be at most 80 characters.")
            payload["unit_price"] = validate_positive_number(
                payload.get("unit_price"), "Unit price", allow_zero=False
            )
            if payload["unit_price"] > MAX_NUMERIC_12_2:
                raise ValidationError("Unit price is too large.")
            # DB-021: current_stock must NOT be included in update payloads.
            # Stock changes ONLY via movement recording (sp_movement_record).
            if "current_stock" in payload:
                if is_update:
                    raise ValidationError("current_stock cannot be updated directly. Use movement recording.")
                payload["current_stock"] = parse_int(payload.get("current_stock"), "Current stock")
                if payload["current_stock"] < 0:
                    raise ValidationError("Current stock cannot be negative.")
                if payload["current_stock"] > MAX_INT:
                    raise ValidationError("Current stock is too large.")
            # Only include reorder_point if explicitly provided
            if "reorder_point" in payload:
                payload["reorder_point"] = parse_int(payload.get("reorder_point"), "Reorder point")
                if payload["reorder_point"] < 0:
                    raise ValidationError("Reorder point cannot be negative.")
                if payload["reorder_point"] > MAX_INT:
                    raise ValidationError("Reorder point is too large.")
            for key in ("demand_rate", "ordering_cost", "holding_cost"):
                if payload.get(key) not in (None, ""):
                    payload[key] = validate_positive_number(payload.get(key), key.replace("_", " ").title(), allow_zero=True)
                    if payload[key] > MAX_NUMERIC_12_2:
                        raise ValidationError(f"{key.replace('_', ' ').title()} is too large.")
            # EOQ trio: if any 1 filled, all 3 required
            eoq_keys = ("demand_rate", "ordering_cost", "holding_cost")
            eoq_filled = [k for k in eoq_keys if payload.get(k) not in (None, "")]
            if eoq_filled and len(eoq_filled) < 3:
                missing = [k.replace("_", " ").title() for k in eoq_keys if k not in eoq_filled]
                raise ValidationError(f"All EOQ fields required. Missing: {', '.join(missing)}")
            payload["supplier_id"] = int(payload["supplier_id"]) if payload.get("supplier_id") else None
        except ValidationError as exc:
            raise ProductError(str(exc)) from exc
        return payload

    @classmethod
    def create(cls, payload: dict) -> int:
        payload = cls.validate_payload(payload, is_update=False)
        existing = ProductRepository.find_by_sku(payload["sku"])
        if existing:
            raise ProductError("SKU already exists.")
        try:
            return ProductRepository.create(payload)
        except Exception as exc:
            # Race backstop: two requests passed the check above; the DB unique
            # constraint (products_sku_key) is the arbiter (fix DB-001).
            from ..security.dberrors import is_unique_violation
            if is_unique_violation(exc):
                raise ProductError("SKU already exists.") from exc
            raise

    @classmethod
    def update(cls, product_id: int, payload: dict) -> None:
        payload = cls.validate_payload(payload, is_update=True)
        ProductRepository.update(product_id, payload)

    @staticmethod
    def delete(product_id: int) -> None:
        ProductRepository.delete(product_id)

    @staticmethod
    def get_all_cached() -> list[dict]:
        """Return all products (cached) for warm-up and dropdowns."""
        from ..utils.cache import products_cache

        def _load():
            from ..repositories import ProductRepository
            return ProductRepository.list(limit=1000, offset=0)[0]

        return products_cache.get_or_set("products:all", _load)
