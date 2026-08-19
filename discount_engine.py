from order_models import Order, CustomerTier


TIER_DISCOUNT_RATES = {
    CustomerTier.STANDARD: 0.0,
    CustomerTier.SILVER: 0.05,
    CustomerTier.GOLD: 0.10,
    CustomerTier.PLATINUM: 0.15,
}

COUPON_CODES = {
    "SAVE10": 0.10,
    "SAVE20": 0.20,
    "WELCOME": 0.15,
}

BULK_DISCOUNT_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.08


def get_tier_discount_rate(order: Order) -> float:
    base_rate = TIER_DISCOUNT_RATES.get(order.customer.tier, 0.0)
    # Loyalty customers get an extra 2% on top of their tier rate.
    if order.customer.is_loyalty_eligible():
        base_rate += 0.02
    return base_rate


def get_coupon_discount_rate(order: Order) -> float:
    if not order.coupon_code:
        return 0.0
    return COUPON_CODES.get(order.coupon_code.upper(), 0.0)


def get_bulk_discount_rate(order: Order) -> float:
    if order.item_count() >= BULK_DISCOUNT_THRESHOLD:
        return BULK_DISCOUNT_RATE
    return 0.0


def calculate_total_discount_rate(order: Order) -> float:
    tier_rate = get_tier_discount_rate(order)
    coupon_rate = get_coupon_discount_rate(order)
    bulk_rate = get_bulk_discount_rate(order)
    # Discounts stack additively, capped at 40% combined - business rule
    # from product: no order should ever be discounted more than 40%.
    combined = tier_rate + coupon_rate + bulk_rate
    return min(combined, 0.40)


def apply_discount(subtotal: float, order: Order) -> float:
    rate = calculate_total_discount_rate(order)
    discount_amount = subtotal * rate
    return subtotal - discount_amount


def calculate_discount_amount(subtotal: float, order: Order) -> float:
    rate = calculate_total_discount_rate(order)
    return subtotal * rate