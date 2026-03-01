"""
Cart Service

Business logic for cart management and checkout.
"""

from typing import Optional
from .models import Cart, CartItem
from .repository import CartRepository
from app.domain.orders.service import OrderService
from app.infrastructure import event_producer


class CartService:
    """
    Service layer for cart operations.
    """

    def __init__(self):
        self.repository = CartRepository()
        self.order_service = OrderService()

    def get_cart(self, session_id: str) -> dict:
        """
        Get cart for a session.

        Args:
            session_id: Session identifier

        Returns:
            Cart dictionary (creates empty cart if not exists)
        """
        cart = self.repository.find_by_session(session_id)
        if not cart:
            cart = Cart(session_id=session_id)

        return {
            "items": [item.to_dict() for item in cart.items],
            "subtotal": cart.subtotal
        }

    def add_item(self, session_id: str, item_data: dict) -> dict:
        """
        Add item to cart.

        Args:
            session_id: Session identifier
            item_data: Item details

        Returns:
            Updated cart dictionary
        """
        cart = self.repository.find_by_session(session_id)
        if not cart:
            cart = Cart(session_id=session_id)

        item = CartItem.from_dict(item_data)
        cart.add_item(item)

        self.repository.save(cart)

        # Publish cart.item_added event
        event_producer.cart_item_added(
            session_id=session_id,
            item=item.to_dict(),
            cart_total=cart.subtotal
        )

        return {
            "items": [i.to_dict() for i in cart.items],
            "subtotal": cart.subtotal
        }

    def remove_item(self, session_id: str, product_id: str) -> Optional[dict]:
        """
        Remove item from cart.

        Args:
            session_id: Session identifier
            product_id: Product to remove

        Returns:
            Updated cart dictionary or None if cart not found
        """
        cart = self.repository.find_by_session(session_id)
        if not cart:
            return None

        cart.remove_item(product_id)
        self.repository.save(cart)

        # Publish cart.item_removed event
        event_producer.cart_item_removed(
            session_id=session_id,
            product_id=product_id,
            cart_total=cart.subtotal
        )

        return {
            "items": [i.to_dict() for i in cart.items],
            "subtotal": cart.subtotal
        }

    def checkout(self, session_id: str, shipping_address: dict,
                 payment_method: str, customer_email: str) -> Optional[dict]:
        """
        Process checkout and create order from cart.

        Args:
            session_id: Session identifier
            shipping_address: Shipping details
            payment_method: Payment info (masked)
            customer_email: Customer email

        Returns:
            Checkout result with order details, or None if cart empty
        """
        cart = self.repository.find_by_session(session_id)
        if not cart or cart.is_empty():
            return None

        # Create order from cart items
        items = [item.to_dict() for item in cart.items]
        order = self.order_service.create_order(
            items=items,
            shipping_address=shipping_address,
            customer_email=customer_email
        )

        # Update order status to processing
        self.order_service.patch_order(order["order_id"], {"status": "processing"})

        # Calculate totals
        subtotal = cart.subtotal
        tax = round(subtotal * 0.08, 2)
        total = round(subtotal + tax, 2)

        # Clear the cart
        self.repository.delete(session_id)

        # Build order result
        order_result = {
            **order,
            "payment_method": payment_method[:4] + "****" if len(payment_method) > 4 else "****",
            "subtotal": subtotal,
            "tax": tax,
            "total": total
        }

        # Publish checkout.completed event
        event_producer.checkout_completed(
            session_id=session_id,
            order=order_result
        )

        return {
            "message": "Order placed successfully",
            "order": order_result,
            "confirmation_number": order["order_id"]
        }

    def get_stats(self) -> dict:
        """Get cart statistics."""
        return {
            "active_carts": self.repository.count()
        }
