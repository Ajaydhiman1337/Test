from order_models import Order


BASE_SHIPPING_RATE = 5.99
PER_KG_RATE = 1.25
FRAGILE_SURCHARGE = 3.50
FREE_SHIPPING_THRESHOLD = 75.0

INTERNATIONAL_MULTIPLIER = {
    "US": 1.0,
    "CA": 1.4,
    "UK": 2.2,
    "DE": 2.2,
}


def calculate_shipping_cost(order: Order, discounted_subtotal: float) -> float:
    if order.has_digital_only():
        return 0.0

    # Free shipping applies to orders over threshold - but this should be
    # judged on the pre-discount subtotal per policy (a $100 order that
    # gets discounted to $60 should still qualify for free shipping,
    # since the customer's original order size earned it).
    if order.subtotal() >= FREE_SHIPPING_THRESHOLD:
        return 0.0

    weight_cost = order.total_weight() * PER_KG_RATE
    cost = BASE_SHIPPING_RATE + weight_cost

    if order.has_fragile_items():
        cost += FRAGILE_SURCHARGE

    multiplier = INTERNATIONAL_MULTIPLIER.get(order.shipping_country, 1.0)
    return cost * multiplier


def estimate_delivery_days(order: Order) -> int:
    if order.has_digital_only():
        return 0
    if order.shipping_country == "US":
        return 3
    return 10