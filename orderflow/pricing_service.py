"""
pricing_service.py
Computes order subtotal, tax, shipping, and grand total.

All monetary math uses Decimal to avoid floating-point rounding drift.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Dict, List

from .models import Customer, Order, OrderItem

TWO_PLACES = Decimal("0.01")

TAX_RATES: Dict[str, Decimal] = {
    "standard": Decimal("0.08"),
    "reduced": Decimal("0.03"),
    "exempt": Decimal("0.00"),
}

FREE_SHIPPING_THRESHOLD = Decimal("75.00")
FLAT_SHIPPING_RATE = Decimal("6.99")
VIP_SHIPPING_DISCOUNT = Decimal("0.50")  # VIPs pay half shipping


def _round(amount: Decimal) -> Decimal:
    return amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_subtotal(items: List[OrderItem]) -> Decimal:
    total = Decimal("0.00")
    for item in items:
        total += item.line_total
    return _round(total)


def calculate_tax(items: List[OrderItem]) -> Decimal:
    total_tax = Decimal("0.00")
    for item in items:
        rate = TAX_RATES.get(item.product.tax_category, TAX_RATES["standard"])
        total_tax += item.line_total * rate
    return _round(total_tax)


def calculate_shipping(subtotal: Decimal, customer: Customer) -> Decimal:
    if subtotal >= FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    rate = FLAT_SHIPPING_RATE
    if customer.is_vip:
        rate = rate * VIP_SHIPPING_DISCOUNT
    return _round(rate)


def price_order(order: Order) -> Order:
    """Populate subtotal/tax/shipping/grand_total on the order in place."""
    order.subtotal = calculate_subtotal(order.items)
    order.tax_total = calculate_tax(order.items)
    order.shipping_total = calculate_shipping(order.subtotal, order.customer)
    order.grand_total = _round(order.subtotal + order.tax_total + order.shipping_total)
    return order
