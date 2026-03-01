"""
Integration Tests for Cart API

Tests the cart and checkout endpoints.
"""

import pytest
import json


class TestCartAPI:
    """Integration tests for /api/cart endpoints."""

    def test_get_empty_cart(self, client):
        """Test getting an empty cart."""
        response = client.get(
            "/api/cart",
            headers={"X-Session-ID": "test-session"}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["items"] == []
        assert data["subtotal"] == 0

    def test_add_item_to_cart(self, client, sample_cart_item):
        """Test adding an item to cart."""
        response = client.post(
            "/api/cart/items",
            data=json.dumps(sample_cart_item),
            content_type="application/json",
            headers={"X-Session-ID": "test-session"}
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert len(data["items"]) == 1
        assert data["items"][0]["product_id"] == "prod_001"
        assert data["subtotal"] == 39.98  # 2 * 19.99

    def test_add_multiple_items(self, client):
        """Test adding multiple items to cart."""
        session_id = "multi-item-session"

        # Add first item
        client.post(
            "/api/cart/items",
            data=json.dumps({
                "product_id": "prod_001",
                "name": "Item 1",
                "quantity": 1,
                "price": 10.00
            }),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Add second item
        response = client.post(
            "/api/cart/items",
            data=json.dumps({
                "product_id": "prod_002",
                "name": "Item 2",
                "quantity": 2,
                "price": 15.00
            }),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert len(data["items"]) == 2
        assert data["subtotal"] == 40.00  # 10 + (2 * 15)

    def test_add_same_item_increases_quantity(self, client):
        """Test that adding the same item increases quantity."""
        session_id = "quantity-session"
        item = {
            "product_id": "prod_001",
            "name": "Test Item",
            "quantity": 1,
            "price": 25.00
        }

        # Add item twice
        client.post(
            "/api/cart/items",
            data=json.dumps(item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        response = client.post(
            "/api/cart/items",
            data=json.dumps(item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        data = json.loads(response.data)
        assert len(data["items"]) == 1
        assert data["items"][0]["quantity"] == 2
        assert data["subtotal"] == 50.00

    def test_remove_item_from_cart(self, client, sample_cart_item):
        """Test removing an item from cart."""
        session_id = "remove-session"

        # Add item
        client.post(
            "/api/cart/items",
            data=json.dumps(sample_cart_item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Remove it
        response = client.delete(
            "/api/cart/items/prod_001",
            headers={"X-Session-ID": session_id}
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["items"] == []
        assert data["subtotal"] == 0

    def test_add_item_missing_product_id(self, client):
        """Test adding item without product_id."""
        response = client.post(
            "/api/cart/items",
            data=json.dumps({"name": "No ID", "quantity": 1, "price": 10}),
            content_type="application/json",
            headers={"X-Session-ID": "test"}
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "product_id" in data["error"]


class TestCheckoutAPI:
    """Integration tests for /api/checkout endpoint."""

    def test_checkout_success(self, client, sample_cart_item, sample_checkout_data):
        """Test successful checkout."""
        session_id = "checkout-session"

        # Add item to cart
        client.post(
            "/api/cart/items",
            data=json.dumps(sample_cart_item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Checkout
        response = client.post(
            "/api/checkout",
            data=json.dumps(sample_checkout_data),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["message"] == "Order placed successfully"
        assert "confirmation_number" in data
        assert data["order"]["status"] == "processing"

    def test_checkout_empty_cart(self, client, sample_checkout_data):
        """Test checkout with empty cart."""
        response = client.post(
            "/api/checkout",
            data=json.dumps(sample_checkout_data),
            content_type="application/json",
            headers={"X-Session-ID": "empty-cart-session"}
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data["error"] == "Cart is empty"

    def test_checkout_missing_fields(self, client, sample_cart_item):
        """Test checkout with missing required fields."""
        session_id = "missing-fields-session"

        # Add item
        client.post(
            "/api/cart/items",
            data=json.dumps(sample_cart_item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Checkout without payment_method
        response = client.post(
            "/api/checkout",
            data=json.dumps({
                "shipping_address": {"street": "123", "city": "C", "state": "S", "zip": "0"},
                "customer_email": "test@test.com"
            }),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "payment_method" in data["error"]

    def test_checkout_clears_cart(self, client, sample_cart_item, sample_checkout_data):
        """Test that checkout clears the cart."""
        session_id = "clear-cart-session"

        # Add item
        client.post(
            "/api/cart/items",
            data=json.dumps(sample_cart_item),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Checkout
        client.post(
            "/api/checkout",
            data=json.dumps(sample_checkout_data),
            content_type="application/json",
            headers={"X-Session-ID": session_id}
        )

        # Check cart is empty
        response = client.get(
            "/api/cart",
            headers={"X-Session-ID": session_id}
        )

        data = json.loads(response.data)
        assert data["items"] == []
