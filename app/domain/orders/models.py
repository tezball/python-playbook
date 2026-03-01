"""
Order Domain Models

Defines the structure of orders and order items.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
import uuid


@dataclass
class OrderItem:
    """Represents a single item in an order."""

    product_id: str
    name: str
    quantity: int
    price: float

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "OrderItem":
        return cls(
            product_id=data["product_id"],
            name=data.get("name", "Unknown"),
            quantity=data.get("quantity", 1),
            price=data.get("price", 0)
        )


@dataclass
class ShippingAddress:
    """Represents a shipping address."""

    street: str
    city: str
    state: str
    zip: str

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "ShippingAddress":
        return cls(
            street=data.get("street", ""),
            city=data.get("city", ""),
            state=data.get("state", ""),
            zip=data.get("zip", "")
        )


@dataclass
class Order:
    """
    Order Entity

    Represents a customer order with items, shipping, and status.
    """

    order_id: str
    items: list[OrderItem]
    shipping_address: ShippingAddress
    customer_email: str
    status: str = "pending"
    total: float = 0.0
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    @classmethod
    def create(cls, items: list[dict], shipping_address: dict, customer_email: str) -> "Order":
        """
        Factory method to create a new order.

        Args:
            items: List of item dictionaries
            shipping_address: Shipping address dictionary
            customer_email: Customer's email

        Returns:
            New Order instance
        """
        order_items = [OrderItem.from_dict(item) for item in items]
        total = sum(item.price * item.quantity for item in order_items)

        return cls(
            order_id=f"ord_{uuid.uuid4().hex[:8]}",
            items=order_items,
            shipping_address=ShippingAddress.from_dict(shipping_address),
            customer_email=customer_email,
            total=total
        )

    def to_dict(self) -> dict:
        """Convert order to dictionary for serialization."""
        return {
            "order_id": self.order_id,
            "items": [item.to_dict() for item in self.items],
            "shipping_address": self.shipping_address.to_dict(),
            "customer_email": self.customer_email,
            "status": self.status,
            "total": self.total,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Order":
        """Create order from dictionary (e.g., from database)."""
        return cls(
            order_id=data["order_id"],
            items=[OrderItem.from_dict(item) for item in data["items"]],
            shipping_address=ShippingAddress.from_dict(data["shipping_address"]),
            customer_email=data["customer_email"],
            status=data.get("status", "pending"),
            total=data.get("total", 0),
            notes=data.get("notes"),
            created_at=datetime.fromisoformat(data["created_at"]) if isinstance(data.get("created_at"), str) else data.get("created_at", datetime.utcnow()),
            updated_at=datetime.fromisoformat(data["updated_at"]) if isinstance(data.get("updated_at"), str) else data.get("updated_at", datetime.utcnow())
        )

    def update_status(self, new_status: str) -> None:
        """Update order status."""
        self.status = new_status
        self.updated_at = datetime.utcnow()

    def add_notes(self, notes: str) -> None:
        """Add notes to order."""
        self.notes = notes
        self.updated_at = datetime.utcnow()
