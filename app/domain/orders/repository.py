"""
Order Repository

Data access layer for orders. Handles all database operations
for the orders collection.
"""

from typing import Optional
from datetime import datetime

from app.infrastructure import db
from .models import Order


class OrderRepository:
    """
    Repository for Order persistence.

    Implements the repository pattern to abstract database operations
    from the business logic.
    """

    def __init__(self):
        self.collection = db.orders

    def find_all(self, status: Optional[str] = None, limit: int = 10) -> list[Order]:
        """
        Find all orders with optional filtering.

        Args:
            status: Filter by order status
            limit: Maximum number of orders to return

        Returns:
            List of Order objects
        """
        query = {}
        if status:
            query["status"] = status

        cursor = self.collection.find(query).limit(limit).sort("created_at", -1)
        return [Order.from_dict(doc) for doc in cursor]

    def find_by_id(self, order_id: str) -> Optional[Order]:
        """
        Find an order by its ID.

        Args:
            order_id: The order identifier

        Returns:
            Order if found, None otherwise
        """
        doc = self.collection.find_one({"order_id": order_id})
        if doc:
            return Order.from_dict(doc)
        return None

    def save(self, order: Order) -> Order:
        """
        Save a new order.

        Args:
            order: Order to save

        Returns:
            Saved order
        """
        self.collection.insert_one(order.to_dict())
        return order

    def update(self, order: Order) -> Order:
        """
        Update an existing order.

        Args:
            order: Order with updated data

        Returns:
            Updated order
        """
        order.updated_at = datetime.utcnow()
        self.collection.update_one(
            {"order_id": order.order_id},
            {"$set": order.to_dict()}
        )
        return order

    def delete(self, order_id: str) -> bool:
        """
        Delete an order.

        Args:
            order_id: Order ID to delete

        Returns:
            True if deleted, False if not found
        """
        result = self.collection.delete_one({"order_id": order_id})
        return result.deleted_count > 0

    def count(self, status: Optional[str] = None) -> int:
        """
        Count orders with optional status filter.

        Args:
            status: Filter by status

        Returns:
            Number of orders
        """
        query = {}
        if status:
            query["status"] = status
        return self.collection.count_documents(query)
