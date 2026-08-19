from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class CustomerTier(Enum):
    STANDARD = "standard"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"


class ProductCategory(Enum):
    ELECTRONICS = "electronics"
    APPAREL = "apparel"
    GROCERY = "grocery"
    DIGITAL = "digital"


@dataclass
class Customer:
    customer_id: str
    name: str
    tier: CustomerTier = CustomerTier.STANDARD
    lifetime_orders: int = 0
    lifetime_spend: float = 0.0
    is_tax_exempt: bool = False
    signup_date: Optional[datetime] = None

    def is_loyalty_eligible(self) -> bool:
        return self.lifetime_orders >= 10 or self.lifetime_spend >= 5000


@dataclass
class Product:
    sku: str
    name: str
    category: ProductCategory
    unit_price: float
    weight_kg: float = 0.0
    is_fragile: bool = False
    taxable: bool = True


@dataclass
class OrderItem:
    product: Product
    quantity: int
    unit_price_override: Optional[float] = None

    def effective_unit_price(self) -> float:
        if self.unit_price_override is not None:
            return self.unit_price_override
        return self.product.unit_price

    def line_subtotal(self) -> float:
        return self.effective_unit_price() * self.quantity

    def total_weight(self) -> float:
        return self.product.weight_kg * self.quantity


@dataclass
class Order:
    order_id: str
    customer: Customer
    items: list = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    coupon_code: Optional[str] = None
    shipping_country: str = "US"
    created_at: Optional[datetime] = None

    def add_item(self, item: OrderItem) -> None:
        self.items.append(item)

    def subtotal(self) -> float:
        return sum(item.line_subtotal() for item in self.items)

    def total_weight(self) -> float:
        return sum(item.total_weight() for item in self.items)

    def has_fragile_items(self) -> bool:
        return any(item.product.is_fragile for item in self.items)

    def has_digital_only(self) -> bool:
        return all(item.product.category == ProductCategory.DIGITAL for item in self.items)

    def item_count(self) -> int:
        return sum(item.quantity for item in self.items)