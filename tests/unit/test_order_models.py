"""
Unit Tests for Order Models

Tests the Order and OrderItem domain models.
"""

import pytest
from app.domain.orders.models import Order, OrderItem, ShippingAddress


class TestOrderItem:
    """Tests for OrderItem model."""

    def test_create_order_item(self):
        """Test creating an OrderItem."""
        item = OrderItem(
            product_id="prod_001",
            name="Test Product",
            quantity=2,
            price=29.99
        )

        assert item.product_id == "prod_001"
        assert item.name == "Test Product"
        assert item.quantity == 2
        assert item.price == 29.99

    def test_order_item_to_dict(self):
        """Test converting OrderItem to dictionary."""
        item = OrderItem(
            product_id="prod_001",
            name="Widget",
            quantity=1,
            price=9.99
        )

        result = item.to_dict()

        assert result == {
            "product_id": "prod_001",
            "name": "Widget",
            "quantity": 1,
            "price": 9.99
        }

    def test_order_item_from_dict(self):
        """Test creating OrderItem from dictionary."""
        data = {
            "product_id": "prod_002",
            "name": "Gadget",
            "quantity": 3,
            "price": 19.99
        }

        item = OrderItem.from_dict(data)

        assert item.product_id == "prod_002"
        assert item.name == "Gadget"
        assert item.quantity == 3
        assert item.price == 19.99


class TestShippingAddress:
    """Tests for ShippingAddress model."""

    def test_create_shipping_address(self):
        """Test creating a ShippingAddress."""
        address = ShippingAddress(
            street="123 Main St",
            city="Boston",
            state="MA",
            zip="02101"
        )

        assert address.street == "123 Main St"
        assert address.city == "Boston"
        assert address.state == "MA"
        assert address.zip == "02101"

    def test_shipping_address_to_dict(self):
        """Test converting ShippingAddress to dictionary."""
        address = ShippingAddress(
            street="456 Oak Ave",
            city="Chicago",
            state="IL",
            zip="60601"
        )

        result = address.to_dict()

        assert result == {
            "street": "456 Oak Ave",
            "city": "Chicago",
            "state": "IL",
            "zip": "60601"
        }


class TestOrder:
    """Tests for Order model."""

    def test_create_order_factory(self):
        """Test creating an Order using factory method."""
        items = [
            {"product_id": "p1", "name": "Item 1", "quantity": 2, "price": 10.00},
            {"product_id": "p2", "name": "Item 2", "quantity": 1, "price": 25.00}
        ]
        address = {"street": "123 Test", "city": "City", "state": "ST", "zip": "12345"}

        order = Order.create(
            items=items,
            shipping_address=address,
            customer_email="test@example.com"
        )

        assert order.order_id.startswith("ord_")
        assert len(order.items) == 2
        assert order.customer_email == "test@example.com"
        assert order.status == "pending"
        assert order.total == 45.00  # (2 * 10) + (1 * 25)

    def test_order_calculate_total(self):
        """Test that order total is calculated correctly."""
        items = [
            {"product_id": "p1", "name": "A", "quantity": 3, "price": 10.00},
            {"product_id": "p2", "name": "B", "quantity": 2, "price": 15.50}
        ]
        address = {"street": "Test", "city": "City", "state": "ST", "zip": "00000"}

        order = Order.create(items, address, "test@test.com")

        # 3 * 10 + 2 * 15.50 = 30 + 31 = 61
        assert order.total == 61.00

    def test_order_update_status(self):
        """Test updating order status."""
        items = [{"product_id": "p1", "name": "X", "quantity": 1, "price": 5.00}]
        address = {"street": "St", "city": "C", "state": "S", "zip": "0"}

        order = Order.create(items, address, "a@b.com")
        original_updated = order.updated_at

        order.update_status("shipped")

        assert order.status == "shipped"
        assert order.updated_at >= original_updated

    def test_order_add_notes(self):
        """Test adding notes to order."""
        items = [{"product_id": "p1", "name": "X", "quantity": 1, "price": 5.00}]
        address = {"street": "St", "city": "C", "state": "S", "zip": "0"}

        order = Order.create(items, address, "a@b.com")

        order.add_notes("Special delivery instructions")

        assert order.notes == "Special delivery instructions"

    def test_order_to_dict(self):
        """Test converting Order to dictionary."""
        items = [{"product_id": "p1", "name": "Test", "quantity": 1, "price": 9.99}]
        address = {"street": "123 Main", "city": "City", "state": "ST", "zip": "12345"}

        order = Order.create(items, address, "test@example.com")
        result = order.to_dict()

        assert "order_id" in result
        assert result["customer_email"] == "test@example.com"
        assert result["status"] == "pending"
        assert len(result["items"]) == 1
        assert "created_at" in result
        assert "updated_at" in result
