"""
order_service.py
Top-level orchestration: creating orders, confirming payment, shipping,
and cancellation. Coordinates InventoryService, PricingService, and
PaymentService, and enforces valid order-status transitions.
"""
from __future__ import annotations

import logging
import uuid
from decimal import Decimal
from typing import Dict, List

from .inventory_service import InsufficientStockError, InventoryService
from .models import Customer, Order, OrderItem, OrderStatus, Product
from .payment_service import PaymentService
from .pricing_service import price_order

logger = logging.getLogger(__name__)


# Transitions allowed *out of* a given status.
_ALLOWED_TRANSITIONS: Dict[OrderStatus, List[OrderStatus]] = {
    OrderStatus.PENDING: [OrderStatus.CONFIRMED, OrderStatus.CANCELLED],
    OrderStatus.CONFIRMED: [OrderStatus.PAID, OrderStatus.CANCELLED],
    OrderStatus.PAID: [OrderStatus.SHIPPED, OrderStatus.CANCELLED, OrderStatus.REFUNDED],
    OrderStatus.SHIPPED: [OrderStatus.DELIVERED],
    OrderStatus.DELIVERED: [OrderStatus.REFUNDED],
    OrderStatus.CANCELLED: [],
    OrderStatus.REFUNDED: [],
}


class InvalidOrderTransitionError(Exception):
    pass


class OrderService:
    def __init__(self, inventory: InventoryService, payments: PaymentService) -> None:
        self._inventory = inventory
        self._payments = payments
        self._orders: Dict[str, Order] = {}

    def _transition(self, order: Order, new_status: OrderStatus) -> None:
        allowed = _ALLOWED_TRANSITIONS.get(order.status, [])
        if new_status not in allowed:
            raise InvalidOrderTransitionError(
                f"Cannot move order {order.order_id} from {order.status} to {new_status}"
            )
        order.status = new_status

    def create_order(self, customer: Customer, items: List[OrderItem]) -> Order:
        if not items:
            raise ValueError("Cannot create an order with no items")

        # Reserve stock for every line item up front. If any reservation
        # fails partway through, release everything we already grabbed so
        # we don't leak reserved inventory on a failed order.
        reserved_so_far: List[OrderItem] = []
        try:
            for item in items:
                self._inventory.reserve(item.product.sku, item.quantity)
                reserved_so_far.append(item)
        except InsufficientStockError:
            for item in reserved_so_far:
                self._inventory.release(item.product.sku, item.quantity)
            raise

        order = Order.new(customer, items)
        price_order(order)
        self._orders[order.order_id] = order
        logger.info("Created order %s for customer %s (total=%s)", order.order_id, customer.customer_id, order.grand_total)
        return order

    def confirm_order(self, order_id: str) -> Order:
        order = self._get(order_id)
        self._transition(order, OrderStatus.CONFIRMED)
        return order

    def pay_order(self, order_id: str, payment_token: str, idempotency_key: str) -> Order:
        order = self._get(order_id)
        self._transition(order, OrderStatus.PAID)
        payment = self._payments.capture_payment(
            order.order_id, order.grand_total, payment_token, idempotency_key
        )
        order.payment = payment
        return order

    def ship_order(self, order_id: str) -> Order:
        order = self._get(order_id)
        self._transition(order, OrderStatus.SHIPPED)
        for item in order.items:
            self._inventory.commit_reserved(item.product.sku, item.quantity)
        return order

    def cancel_order(self, order_id: str) -> Order:
        order = self._get(order_id)
        self._transition(order, OrderStatus.CANCELLED)
        for item in order.items:
            self._inventory.release(item.product.sku, item.quantity)
        if order.payment is not None:
            self._payments.refund_payment(order.payment, order.payment.amount)
        return order

    def _get(self, order_id: str) -> Order:
        order = self._orders.get(order_id)
        if order is None:
            raise KeyError(f"Unknown order_id: {order_id}")
        return order
