from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import Enum
import sys


class OrderStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    PAID = "PAID"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"
    REFUNDED = "REFUNDED"


@dataclass(frozen=True, slots=True, order=True, kw_only=True)
class OrderItem:
    product_id: int
    name: str
    quantity: int = field(default=1, compare=False)
    unit_price: float

    @property
    def subtotal(self) -> float:
        return self.quantity * self.unit_price

    def __post_init__(self) -> None:
        if self.quantity <= 0 or self.unit_price < 0:
            raise ValueError("quantity має бути > 0, а unit_price >= 0")


@dataclass(frozen=True, slots=True, order=True)
class Order:
    order_id: int
    customer: str = field(compare=False)
    items: list[OrderItem] = field(default_factory=list, compare=False)
    status: OrderStatus = field(default=OrderStatus.PENDING, compare=False)
    created_at: datetime = field(default_factory=datetime.now, compare=False)

    def total(self) -> float:
        return sum(item.subtotal for item in self.items)

    def add_item(self, item: OrderItem) -> Order:
        return replace(self, items=[*self.items, item])


@dataclass
class BaseEntity:
    id: int
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class Product(BaseEntity):
    name: str
    price: float
    category: str = "general"


@dataclass(slots=True)
class _OrderWithoutSlots:
    order_id: int
    customer: str


@dataclass(slots=False)
class _OrderWithDict:
    order_id: int
    customer: str


if __name__ == "__main__":
    print("--- Створення замовлення ---")
    item1 = OrderItem(product_id=1, name="Python книга", quantity=1, unit_price=499.0)
    item2 = OrderItem(product_id=2, name="Клавіатура", quantity=1, unit_price=1800.0)
    order1 = Order(order_id=1002, customer="Марія Коваль", items=[item1, item2])
    order2 = Order(order_id=1001, customer="Іван Петренко", items=[item1])

    print(item1)
    print(item2)
    print(order1)
    print("Сума:", f"{order1.total():.2f}")

    print("\n--- Додавання товару (replace) ---")
    item3 = OrderItem(product_id=3, name="USB-хаб", quantity=2, unit_price=350.0)
    order2_updated = order2.add_item(item3)
    print("Оригінал:", order2)
    print("Новий:", order2_updated)
    print("Сума:", f"{order2_updated.total():.2f}")

    print("\n--- Зміна статусу через replace ---")
    order2_confirmed = replace(order2_updated, status=OrderStatus.CONFIRMED)
    print(order2_confirmed)

    print("\n--- Сортування за order_id (order=True) ---")
    sorted_orders = sorted([order1, order2])
    print(sorted_orders)

    print("\n--- Використання як ключ словника (frozen=True) ---")
    cache: dict[Order, str] = {order1: "processed"}
    print("order1 in cache:", order1 in cache, "->", cache[order1])

    print("\n--- Пам'ять ---")
    with_slots = _OrderWithoutSlots(1, "Test")
    without_slots = _OrderWithDict(1, "Test")
    print(f"Order (slots=True): {sys.getsizeof(with_slots)} байт (немає __dict__: {not hasattr(with_slots, '__dict__')})")
    print(f"Order (slots=False): {sys.getsizeof(without_slots) + sys.getsizeof(without_slots.__dict__)} байт")

    prod = Product(id=10, name="Мишка", price=650.0)
    print("\n--- Наслідування Product(BaseEntity) ---")
    print(prod)