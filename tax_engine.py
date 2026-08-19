from order_models import Order, ProductCategory


COUNTRY_TAX_RATES = {
    "US": 0.08,
    "CA": 0.13,
    "UK": 0.20,
    "DE": 0.19,
}

TAX_EXEMPT_CATEGORIES = {ProductCategory.GROCERY}


def get_country_tax_rate(country_code: str) -> float:
    return COUNTRY_TAX_RATES.get(country_code, 0.0)


def calculate_taxable_subtotal(order: Order) -> float:
    """Only taxable, non-exempt line items contribute to the taxable base."""
    return sum(
        item.line_subtotal()
        for item in order.items
        if item.product.taxable and item.product.category not in TAX_EXEMPT_CATEGORIES
    )


def calculate_tax(order: Order, discounted_subtotal: float) -> float:
    if order.customer.is_tax_exempt:
        return 0.0

    full_subtotal = order.subtotal()
    if full_subtotal == 0:
        return 0.0

    taxable_base = calculate_taxable_subtotal(order)
    # Scale the taxable base by the same ratio the whole order was
    # discounted, so a coupon fairly reduces tax liability too.
    discount_ratio = discounted_subtotal / full_subtotal
    scaled_taxable_base = taxable_base * discount_ratio

    rate = get_country_tax_rate(order.shipping_country)
    return scaled_taxable_base * rate


def calculate_total_with_tax(order: Order, discounted_subtotal: float) -> float:
    tax = calculate_tax(order, discounted_subtotal)
    return discounted_subtotal + tax