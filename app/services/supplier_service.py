"""Supplier service."""
from __future__ import annotations

from ..repositories import SupplierRepository
from ..security.dberrors import is_unique_violation
from ..security.validators import (
    ValidationError,
    parse_int,
    validate_positive_number,
    validate_string_length,
)

SUPPLIER_TONES = ("amber", "green", "blue", "ink")


class SupplierError(ValueError):
    pass


class SupplierService:
    @staticmethod
    def list_all():
        return SupplierRepository.list_all()

    @staticmethod
    def validate_payload(payload: dict) -> dict:
        try:
            payload["name"] = validate_string_length(payload.get("name", ""), "Supplier name", 2, 150)
            payload["location"] = (payload.get("location") or "").strip() or None
            if payload["location"] and len(payload["location"]) > 100:
                raise ValidationError("Location must be at most 100 characters.")
            payload["lead_days"] = parse_int(payload.get("lead_days"), "Lead time")
            if payload["lead_days"] < 0:
                raise ValidationError("Lead time cannot be negative.")
            if payload["lead_days"] > 365:
                raise ValidationError("Lead time cannot exceed 365 days.")
            payload["spend_amount"] = validate_positive_number(
                payload.get("spend_amount"), "YTD spend", allow_zero=True
            )
            if payload["spend_amount"] > 9_999_999_999.99:
                raise ValidationError("YTD spend is too large.")
            payload["reliability"] = validate_positive_number(
                payload.get("reliability") or 90.0, "Reliability"
            )
            if payload["reliability"] > 100:
                raise ValidationError("Reliability cannot exceed 100.")
            payload["tone"] = payload.get("tone") or "amber"
            if payload["tone"] not in SUPPLIER_TONES:
                raise ValidationError(
                    f"Tone must be one of: {', '.join(SUPPLIER_TONES)}."
                )
        except ValidationError as exc:
            raise SupplierError(str(exc)) from exc
        return payload

    @classmethod
    def create(cls, payload: dict) -> int:
        payload = cls.validate_payload(payload)
        if SupplierRepository.name_exists(payload["name"]):
            raise SupplierError(f"A supplier named '{payload['name']}' already exists.")
        try:
            return SupplierRepository.create(payload)
        except Exception as exc:
            if is_unique_violation(exc):
                raise SupplierError(
                    f"A supplier named '{payload['name']}' already exists."
                ) from exc
            raise

    @classmethod
    def create_with_products(cls, payload: dict, product_payloads: list[dict]) -> int:
        """Create a supplier together with its products (single transaction).

        Supplier names are unique among active rows: the case-insensitive
        pre-check gives the friendly error, and the exact-match DB index
        backstops identical-name races (case-variant races are not covered).
        """
        if not product_payloads:
            raise SupplierError("Add at least one product for this supplier.")
        payload = cls.validate_payload(payload)
        if SupplierRepository.name_exists(payload["name"]):
            raise SupplierError(f"A supplier named '{payload['name']}' already exists.")
        try:
            return SupplierRepository.create_with_products(payload, product_payloads)
        except Exception as exc:
            if is_unique_violation(exc):
                raise SupplierError(
                    "That supplier or one of its product SKUs already exists."
                ) from exc
            raise

    @classmethod
    def update(cls, supplier_id: int, payload: dict) -> None:
        payload = cls.validate_payload(payload)
        if SupplierRepository.name_exists(payload["name"], exclude_id=supplier_id):
            raise SupplierError(f"A supplier named '{payload['name']}' already exists.")
        try:
            SupplierRepository.update(supplier_id, payload)
        except Exception as exc:
            if is_unique_violation(exc):
                raise SupplierError(
                    f"A supplier named '{payload['name']}' already exists."
                ) from exc
            raise

    @staticmethod
    def delete(supplier_id: int) -> None:
        SupplierRepository.delete(supplier_id)

    @staticmethod
    def get_all_cached() -> list[dict]:
        """Return all suppliers (cached) for warm-up and dropdowns."""
        from ..utils.cache import suppliers_cache

        def _load():
            return SupplierRepository.list_all()

        return suppliers_cache.get_or_set("suppliers:all", _load)
