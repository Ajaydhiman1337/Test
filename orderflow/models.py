"""
models.py
Core domain models for the OrderFlow order-processing backend.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional


class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    AUTHORIZED = "authorized"
    CAPTURED = "captured"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


@dataclass
class Product:
    sku: str
    name: str
    unit_price: Decimal
    weight_kg: Decimal = Decimal("0.0")
    tax_category: str = "standard"


@dataclass
class OrderItem:
    product: Product
    quantity: int
    unit_price_at_purchase: Decimal

    @property
    def line_total(self) -> Decimal:
        return (self.unit_price_at_purchase * self.quantity).quantize(Decimal("0.01"))


@dataclass
class Customer:
    customer_id: str
    email: str
    loyalty_points: int = 0
    is_vip: bool = False


@dataclass
class Payment:
    payment_id: str
    order_id: str
    amount: Decimal
    status: PaymentStatus = PaymentStatus.PENDING
    idempotency_key: Optional[str] = None
    refunded_amount: Decimal = Decimal("0.00")
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Order:
    order_id: str
    customer: Customer
    items: List[OrderItem]
    status: OrderStatus = OrderStatus.PENDING
    subtotal: Decimal = Decimal("0.00")
    tax_total: Decimal = Decimal("0.00")
    shipping_total: Decimal = Decimal("0.00")
    grand_total: Decimal = Decimal("0.00")
    created_at: datetime = field(default_factory=datetime.utcnow)
    payment: Optional[Payment] = None

    @staticmethod
    def new(customer: Customer, items: List[OrderItem]) -> "Order":
        return Order(order_id=str(uuid.uuid4()), customer=customer, items=items)
