"""
Order Service

Business logic for order management.
"""

from typing import Optional
from .models import Order
from .repository import OrderRepository
from app.infrastructure import event_producer


class OrderService:
    """
    Service layer for order operations.

    Contains the business logic for order management,
    delegating persistence to the repository.
    """

    def __init__(self):
        self.repository = OrderRepository()

    def list_orders(self, status: Optional[str] = None, limit: int = 10) -> dict:
        """
        List orders with optional filtering.

        Args:
            status: Filter by order status
            limit: Maximum orders to return

        Returns:
            Dictionary with orders list and metadata
        """
        orders = self.repository.find_all(status=status, limit=limit)
        total = self.repository.count(status=status)

        return {
            "orders": [order.to_dict() for order in orders],
            "total": total,
            "limit": limit
        }

    def get_order(self, order_id: str) -> Optional[dict]:
        """
        Get a single order by ID.

        Args:
            order_id: Order identifier

        Returns:
            Order dictionary or None if not found
        """
        order = self.repository.find_by_id(order_id)
        if order:
            return order.to_dict()
        return None

    def create_order(self, items: list[dict], shipping_address: dict, customer_email: str) -> dict:
        """
        Create a new order.

        Args:
            items: List of order items
            shipping_address: Shipping address details
            customer_email: Customer's email

        Returns:
            Created order dictionary
        """
        order = Order.create(
            items=items,
            shipping_address=shipping_address,
            customer_email=customer_email
        )
        self.repository.save(order)

        order_dict = order.to_dict()

        # Publish order.created event
        event_producer.order_created(order_dict)

        # Send notification event for order confirmation email
        event_producer.send_notification(
            notification_type="order_confirmation",
            recipient=customer_email,
            data={
                "order_id": order.order_id,
                "total": order.total
            }
        )

        return order_dict

    def update_order(self, order_id: str, data: dict) -> Optional[dict]:
        """
        Fully update an order (PUT).

        Args:
            order_id: Order to update
            data: Complete order data

        Returns:
            Updated order dictionary or None if not found
        """
        existing = self.repository.find_by_id(order_id)
        if not existing:
            return None

        old_status = existing.status

        # Create new order from data, preserving ID and timestamps
        updated = Order.create(
            items=data.get("items", []),
            shipping_address=data.get("shipping_address", {}),
            customer_email=data.get("customer_email", existing.customer_email)
        )
        updated.order_id = order_id
        updated.created_at = existing.created_at
        updated.status = data.get("status", existing.status)
        updated.notes = data.get("notes", existing.notes)

        self.repository.update(updated)

        updated_dict = updated.to_dict()

        # Publish order.updated event
        event_producer.order_updated(updated_dict, data)

        # Check if status changed
        if updated.status != old_status:
            event_producer.order_status_changed(order_id, old_status, updated.status)

        return updated_dict

    def patch_order(self, order_id: str, data: dict) -> Optional[dict]:
        """
        Partially update an order (PATCH).

        Args:
            order_id: Order to update
            data: Fields to update

        Returns:
            Updated order dictionary or None if not found
        """
        order = self.repository.find_by_id(order_id)
        if not order:
            return None

        old_status = order.status

        # Only update allowed fields
        if "status" in data:
            order.update_status(data["status"])
        if "notes" in data:
            order.add_notes(data["notes"])
        if "shipping_address" in data:
            from .models import ShippingAddress
            order.shipping_address = ShippingAddress.from_dict(data["shipping_address"])

        self.repository.update(order)

        order_dict = order.to_dict()

        # Publish order.updated event
        event_producer.order_updated(order_dict, data)

        # Check if status changed
        if order.status != old_status:
            event_producer.order_status_changed(order_id, old_status, order.status)

        return order_dict

    def delete_order(self, order_id: str) -> bool:
        """
        Delete an order.

        Args:
            order_id: Order to delete

        Returns:
            True if deleted, False if not found
        """
        deleted = self.repository.delete(order_id)

        if deleted:
            # Publish order.deleted event
            event_producer.order_deleted(order_id)

        return deleted

    def get_stats(self) -> dict:
        """
        Get order statistics.

        Returns:
            Statistics dictionary
        """
        return {
            "total_orders": self.repository.count(),
            "pending": self.repository.count(status="pending"),
            "processing": self.repository.count(status="processing"),
            "shipped": self.repository.count(status="shipped")
        }
