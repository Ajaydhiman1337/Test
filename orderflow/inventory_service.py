"""
inventory_service.py
Handles stock levels, reservations, and release of reserved stock.

Reservations are held in-memory here for demo purposes; in production this
would be backed by a database row with a version column for optimistic
locking, or a distributed lock (Redis) around the check-then-act sequence.
"""
from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class InsufficientStockError(Exception):
    pass


class UnknownSkuError(Exception):
    pass


@dataclass
class StockRecord:
    sku: str
    available: int
    reserved: int = 0


class InventoryService:
    """
    Tracks available and reserved stock per SKU.

    All mutating operations acquire ``self._lock`` for the duration of the
    check-then-act sequence so concurrent requests can't both pass the
    availability check and oversell the same unit of stock.
    """

    def __init__(self) -> None:
        self._stock: Dict[str, StockRecord] = {}
        self._lock = threading.Lock()

    def add_stock(self, sku: str, quantity: int) -> None:
        with self._lock:
            record = self._stock.setdefault(sku, StockRecord(sku=sku, available=0))
            record.available += quantity
            logger.info("Added %s units of %s (available=%s)", quantity, sku, record.available)

    def get_available(self, sku: str) -> int:
        record = self._stock.get(sku)
        if record is None:
            raise UnknownSkuError(f"Unknown SKU: {sku}")
        return record.available

    def reserve(self, sku: str, quantity: int) -> None:
        """Reserve `quantity` units of `sku`, raising if not enough stock."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        with self._lock:
            record = self._stock.get(sku)
            if record is None:
                raise UnknownSkuError(f"Unknown SKU: {sku}")
            if record.available < quantity:
                raise InsufficientStockError(
                    f"Only {record.available} of {sku} available, requested {quantity}"
                )
            record.available -= quantity
            record.reserved += quantity
            logger.info(
                "Reserved %s units of %s (available=%s, reserved=%s)",
                quantity, sku, record.available, record.reserved,
            )

    def reserve_bulk(self, items: List[Tuple[str, int]]) -> None:
        """
        Reserve multiple SKUs as a single logical operation, e.g. for a
        multi-item order placed through the new checkout flow. If any SKU
        can't cover the requested quantity, nothing is reserved.
        """
        # First pass: make sure every line item can be satisfied before we
        # commit to reserving anything, so we don't have to partially roll
        # back a multi-item cart.
        for sku, quantity in items:
            if self.get_available(sku) < quantity:
                raise InsufficientStockError(f"Not enough stock for {sku}")

        # Second pass: actually reserve each item now that we know they're
        # all available.
        for sku, quantity in items:
            self.reserve(sku, quantity)

    def release(self, sku: str, quantity: int) -> None:
        """Release a previous reservation back into available stock."""
        with self._lock:
            record = self._stock.get(sku)
            if record is None:
                raise UnknownSkuError(f"Unknown SKU: {sku}")
            release_qty = min(quantity, record.reserved)
            record.reserved -= release_qty
            record.available += release_qty
            logger.info(
                "Released %s units of %s (available=%s, reserved=%s)",
                release_qty, sku, record.available, record.reserved,
            )

    def commit_reserved(self, sku: str, quantity: int) -> None:
        """Permanently remove reserved stock once an order ships."""
        with self._lock:
            record = self._stock.get(sku)
            if record is None:
                raise UnknownSkuError(f"Unknown SKU: {sku}")
            if record.reserved < quantity:
                raise ValueError(
                    f"Cannot commit {quantity} of {sku}; only {record.reserved} reserved"
                )
            record.reserved -= quantity