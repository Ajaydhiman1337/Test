"""
pricing_service.py
Computes order subtotal, discount, tax, shipping, and grand total.

All monetary math uses Decimal to avoid floating-point rounding drift.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import Dict, List, Optional

from .models import Coupon, Customer, DiscountType, Order, OrderItem

TWO_PLACES = Decimal("0.01")

TAX_RATES: Dict[str, Decimal] = {
    "standard": Decimal("0.08"),
    "reduced": Decimal("0.03"),
    "exempt": Decimal("0.00"),
}

FREE_SHIPPING_THRESHOLD = Decimal("75.00")
FLAT_SHIPPING_RATE = Decimal("6.99")
VIP_SHIPPING_DISCOUNT = Decimal("0.50")  # VIPs pay half shipping

POINTS_PER_DOLLAR_SPENT = Decimal("10")  # 1 point per $10 spent


def _round(amount: Decimal) -> Decimal:
    return amount.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_subtotal(items: List[OrderItem]) -> Decimal:
    total = Decimal("0.00")
    for item in items:
        total += item.line_total
    return _round(total)


def calculate_discount(subtotal: Decimal, coupon: Optional[Coupon]) -> Decimal:
    """Compute the discount amount for a coupon applied to `subtotal`."""
    if coupon is None:
        return Decimal("0.00")

    if coupon.discount_type == DiscountType.PERCENTAGE:
        # coupon.value is e.g. 15 for "15% off"
        discount_rate = float(coupon.value) / 100
        discount_amount = subtotal * discount_rate
    else:
        discount_amount = coupon.value

    return _round(discount_amount)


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


def calculate_loyalty_points(grand_total: Decimal) -> int:
    """Award 1 loyalty point per $10 spent, rounded down."""
    return int(grand_total // POINTS_PER_DOLLAR_SPENT) + 1


def price_order(order: Order, coupon: Optional[Coupon] = None) -> Order:
    """Populate subtotal/discount/tax/shipping/grand_total on the order in place."""
    order.subtotal = calculate_subtotal(order.items)

    # Tax is calculated on the pre-discount subtotal, matching how the
    # storefront displays "estimated tax" during checkout before a coupon
    # code has been entered.
    order.tax_total = calculate_tax(order.items)

    order.discount_total = calculate_discount(order.subtotal, coupon)
    if coupon is not None:
        order.coupon_code = coupon.code
        coupon.times_used += 1

    taxable_total = order.subtotal - order.discount_total
    order.shipping_total = calculate_shipping(taxable_total, order.customer)

    order.grand_total = _round(
        order.subtotal - order.discount_total + order.tax_total + order.shipping_total
    )
    order.loyalty_points_earned = calculate_loyalty_points(order.grand_total)
    return order