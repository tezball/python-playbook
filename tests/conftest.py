"""
Pytest Configuration and Fixtures

This module contains shared fixtures used across all tests.
"""

import pytest
import mongomock
from flask import Flask


@pytest.fixture
def app():
    """
    Create a Flask application configured for testing.

    Returns:
        Flask app instance with test configuration
    """
    from app.main import create_app
    from app.infrastructure import db

    # Create app
    application = create_app()
    application.config["TESTING"] = True

    # Use mongomock for testing (in-memory MongoDB)
    mock_client = mongomock.MongoClient()
    db._client = mock_client
    db._db = mock_client.test_ecommerce

    yield application

    # Cleanup
    mock_client.close()


@pytest.fixture
def client(app):
    """
    Create a test client for making HTTP requests.

    Args:
        app: Flask application fixture

    Returns:
        Flask test client
    """
    return app.test_client()


@pytest.fixture
def sample_order_data():
    """
    Sample order data for testing.

    Returns:
        Dictionary with valid order data
    """
    return {
        "items": [
            {"product_id": "prod_001", "name": "Test Widget", "quantity": 2, "price": 29.99},
            {"product_id": "prod_002", "name": "Test Gadget", "quantity": 1, "price": 49.99}
        ],
        "shipping_address": {
            "street": "123 Test Street",
            "city": "Test City",
            "state": "TS",
            "zip": "12345"
        },
        "customer_email": "test@example.com"
    }


@pytest.fixture
def sample_cart_item():
    """
    Sample cart item data for testing.

    Returns:
        Dictionary with valid cart item data
    """
    return {
        "product_id": "prod_001",
        "name": "Test Product",
        "quantity": 2,
        "price": 19.99
    }


@pytest.fixture
def sample_checkout_data():
    """
    Sample checkout data for testing.

    Returns:
        Dictionary with valid checkout data
    """
    return {
        "shipping_address": {
            "street": "456 Checkout Ave",
            "city": "Order City",
            "state": "OC",
            "zip": "67890"
        },
        "payment_method": "4242424242424242",
        "customer_email": "checkout@example.com"
    }
