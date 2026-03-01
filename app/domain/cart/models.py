"""
Cart Domain Models

Defines the structure of shopping carts and cart items.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class CartItem:
    """Represents a single item in a cart."""

    product_id: str
    name: str
    quantity: int
    price: float

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "CartItem":
        return cls(
            product_id=data["product_id"],
            name=data.get("name", "Unknown"),
            quantity=data.get("quantity", 1),
            price=data.get("price", 0)
        )


@dataclass
class Cart:
    """
    Cart Entity

    Represents a shopping cart for a session.
    """

    session_id: str
    items: list[CartItem] = field(default_factory=list)
    subtotal: float = 0.0
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def add_item(self, item: CartItem) -> None:
        """
        Add an item to the cart or update quantity if exists.

        Args:
            item: CartItem to add
        """
        existing = next(
            (i for i in self.items if i.product_id == item.product_id),
            None
        )

        if existing:
            existing.quantity += item.quantity
        else:
            self.items.append(item)

        self._recalculate_subtotal()
        self.updated_at = datetime.utcnow()

    def remove_item(self, product_id: str) -> bool:
        """
        Remove an item from the cart.

        Args:
            product_id: Product to remove

        Returns:
            True if removed, False if not found
        """
        original_count = len(self.items)
        self.items = [i for i in self.items if i.product_id != product_id]

        if len(self.items) < original_count:
            self._recalculate_subtotal()
            self.updated_at = datetime.utcnow()
            return True
        return False

    def _recalculate_subtotal(self) -> None:
        """Recalculate cart subtotal."""
        self.subtotal = sum(item.price * item.quantity for item in self.items)

    def clear(self) -> None:
        """Clear all items from cart."""
        self.items = []
        self.subtotal = 0.0
        self.updated_at = datetime.utcnow()

    def is_empty(self) -> bool:
        """Check if cart is empty."""
        return len(self.items) == 0

    def to_dict(self) -> dict:
        """Convert cart to dictionary."""
        return {
            "session_id": self.session_id,
            "items": [item.to_dict() for item in self.items],
            "subtotal": self.subtotal,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Cart":
        """Create cart from dictionary."""
        return cls(
            session_id=data["session_id"],
            items=[CartItem.from_dict(item) for item in data.get("items", [])],
            subtotal=data.get("subtotal", 0),
            created_at=datetime.fromisoformat(data["created_at"]) if isinstance(data.get("created_at"), str) else data.get("created_at", datetime.utcnow()),
            updated_at=datetime.fromisoformat(data["updated_at"]) if isinstance(data.get("updated_at"), str) else data.get("updated_at", datetime.utcnow())
        )
