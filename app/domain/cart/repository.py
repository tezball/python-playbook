"""
Cart Repository

Data access layer for shopping carts.
"""

from typing import Optional
from datetime import datetime

from app.infrastructure import db
from .models import Cart


class CartRepository:
    """
    Repository for Cart persistence.
    """

    def __init__(self):
        self.collection = db.carts

    def find_by_session(self, session_id: str) -> Optional[Cart]:
        """
        Find a cart by session ID.

        Args:
            session_id: Session identifier

        Returns:
            Cart if found, None otherwise
        """
        doc = self.collection.find_one({"session_id": session_id})
        if doc:
            return Cart.from_dict(doc)
        return None

    def save(self, cart: Cart) -> Cart:
        """
        Save or update a cart.

        Uses upsert to create if not exists.

        Args:
            cart: Cart to save

        Returns:
            Saved cart
        """
        cart.updated_at = datetime.utcnow()
        self.collection.update_one(
            {"session_id": cart.session_id},
            {"$set": cart.to_dict()},
            upsert=True
        )
        return cart

    def delete(self, session_id: str) -> bool:
        """
        Delete a cart by session ID.

        Args:
            session_id: Session identifier

        Returns:
            True if deleted
        """
        result = self.collection.delete_one({"session_id": session_id})
        return result.deleted_count > 0

    def count(self) -> int:
        """Count active carts."""
        return self.collection.count_documents({})
