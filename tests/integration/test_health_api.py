"""
Integration Tests for Health API

Tests the health check endpoint.
"""

import pytest
import json


class TestHealthAPI:
    """Integration tests for /health endpoint."""

    def test_health_check(self, client):
        """Test health check returns expected structure."""
        response = client.get("/health")

        assert response.status_code == 200
        data = json.loads(response.data)

        # Check structure
        assert "status" in data
        assert "timestamp" in data
        assert "database" in data
        assert "metrics" in data

        # Check database info
        assert "connected" in data["database"]
        assert "status" in data["database"]

        # Check metrics structure
        assert "orders" in data["metrics"]
        assert "carts" in data["metrics"]
        assert "auth" in data["metrics"]

    def test_health_check_returns_metrics(self, client, sample_order_data):
        """Test health check includes accurate metrics."""
        # Create an order
        client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )

        # Check health
        response = client.get("/health")
        data = json.loads(response.data)

        assert data["metrics"]["orders"]["total_orders"] >= 1
