"""
Integration Tests for Orders API

Tests the order endpoints with a mock database.
"""

import pytest
import json


class TestOrdersAPI:
    """Integration tests for /api/orders endpoints."""

    def test_list_orders_empty(self, client):
        """Test listing orders when none exist."""
        response = client.get("/api/orders")

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["orders"] == []
        assert data["total"] == 0

    def test_create_order_success(self, client, sample_order_data):
        """Test creating an order successfully."""
        response = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )

        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["order_id"].startswith("ord_")
        assert data["status"] == "pending"
        assert data["customer_email"] == "test@example.com"
        assert len(data["items"]) == 2

    def test_create_order_missing_fields(self, client):
        """Test creating an order with missing required fields."""
        incomplete_data = {"items": []}

        response = client.post(
            "/api/orders",
            data=json.dumps(incomplete_data),
            content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_create_order_no_body(self, client):
        """Test creating an order without request body."""
        response = client.post(
            "/api/orders",
            content_type="application/json"
        )

        assert response.status_code == 400

    def test_get_order_success(self, client, sample_order_data):
        """Test retrieving an order by ID."""
        # First create an order
        create_response = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )
        order_id = json.loads(create_response.data)["order_id"]

        # Then retrieve it
        response = client.get(f"/api/orders/{order_id}")

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["order_id"] == order_id

    def test_get_order_not_found(self, client):
        """Test retrieving a non-existent order."""
        response = client.get("/api/orders/ord_nonexistent")

        assert response.status_code == 404
        data = json.loads(response.data)
        assert data["error"] == "Order not found"

    def test_patch_order_status(self, client, sample_order_data):
        """Test updating order status with PATCH."""
        # Create order
        create_response = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )
        order_id = json.loads(create_response.data)["order_id"]

        # Update status
        response = client.patch(
            f"/api/orders/{order_id}",
            data=json.dumps({"status": "shipped"}),
            content_type="application/json"
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "shipped"

    def test_delete_order_success(self, client, sample_order_data):
        """Test deleting an order."""
        # Create order
        create_response = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )
        order_id = json.loads(create_response.data)["order_id"]

        # Delete it
        response = client.delete(f"/api/orders/{order_id}")

        assert response.status_code == 204

        # Verify it's gone
        get_response = client.get(f"/api/orders/{order_id}")
        assert get_response.status_code == 404

    def test_delete_order_not_found(self, client):
        """Test deleting a non-existent order."""
        response = client.delete("/api/orders/ord_nonexistent")

        assert response.status_code == 404

    def test_list_orders_with_filter(self, client, sample_order_data):
        """Test listing orders with status filter."""
        # Create two orders
        client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )

        response2 = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )
        order_id = json.loads(response2.data)["order_id"]

        # Update one to shipped
        client.patch(
            f"/api/orders/{order_id}",
            data=json.dumps({"status": "shipped"}),
            content_type="application/json"
        )

        # Filter by status
        response = client.get("/api/orders?status=shipped")

        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data["orders"]) == 1
        assert data["orders"][0]["status"] == "shipped"
