from order_models import Order, OrderStatus
from discount_engine import apply_discount, calculate_discount_amount
from tax_engine import calculate_tax, calculate_total_with_tax
from shipping_calculator import calculate_shipping_cost, estimate_delivery_days


class OrderProcessingError(Exception):
    pass


def validate_order(order: Order) -> None:
    if not order.items:
        raise OrderProcessingError(f"Order {order.order_id} has no items")
    if order.item_count() <= 0:
        raise OrderProcessingError(f"Order {order.order_id} has zero total quantity")


def process_order(order: Order) -> dict:
    validate_order(order)

    subtotal = order.subtotal()
    discount_amount = calculate_discount_amount(subtotal, order)
    discounted_subtotal = apply_discount(subtotal, order)

    tax = calculate_tax(order, discounted_subtotal)
    shipping = calculate_shipping_cost(order, discounted_subtotal)

    grand_total = discounted_subtotal + tax + shipping

    order.status = OrderStatus.CONFIRMED
    order.customer.lifetime_orders += 1
    order.customer.lifetime_spend += grand_total

    return {
        "order_id": order.order_id,
        "subtotal": subtotal,
        "discount_amount": discount_amount,
        "discounted_subtotal": discounted_subtotal,
        "tax": tax,
        "shipping": shipping,
        "grand_total": grand_total,
        "delivery_days": estimate_delivery_days(order),
    }


def cancel_order(order: Order, original_grand_total: float) -> None:
    if order.status == OrderStatus.SHIPPED:
        raise OrderProcessingError("Cannot cancel a shipped order")
    order.status = OrderStatus.CANCELLED
    order.customer.lifetime_orders -= 1
    order.customer.lifetime_spend -= original_grand_total