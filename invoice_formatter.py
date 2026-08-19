from order_models import Order


def format_money(amount: float) -> str:
    return f"${amount:,.2f}"


def format_line_item(item) -> str:
    return (
        f"  {item.product.name:<25} x{item.quantity:<3} "
        f"@ {format_money(item.effective_unit_price())} = "
        f"{format_money(item.line_subtotal())}"
    )


def format_invoice(order: Order, result: dict) -> str:
    lines = [
        f"=== Invoice for Order {result['order_id']} ===",
        f"Customer: {order.customer.name} ({order.customer.tier.value})",
        "",
        "Items:",
    ]
    for item in order.items:
        lines.append(format_line_item(item))

    lines += [
        "",
        f"Subtotal:        {format_money(result['subtotal'])}",
        f"Discount:       -{format_money(result['discount_amount'])}",
        f"After Discount:  {format_money(result['discounted_subtotal'])}",
        f"Tax:             {format_money(result['tax'])}",
        f"Shipping:        {format_money(result['shipping'])}",
        f"-----------------------------",
        f"Grand Total:     {format_money(result['grand_total'])}",
        "",
        f"Estimated delivery: {result['delivery_days']} day(s)",
    ]
    return "\n".join(lines)


def format_customer_summary(order: Order) -> str:
    c = order.customer
    return (
        f"{c.name}: {c.lifetime_orders} orders, "
        f"{format_money(c.lifetime_spend)} lifetime spend, "
        f"tier={c.tier.value}"
    )