"""
Flask E-Commerce Demo Application

A learning project demonstrating DDD architecture, MongoDB,
and various HTTP methods through real-world use cases.
"""

from flask import Flask

from app.infrastructure import db, event_producer
from app.api import orders_bp, cart_bp, auth_bp, health_bp, pages_bp


def create_app() -> Flask:
    """
    Application factory.

    Creates and configures the Flask application.
    """
    app = Flask(__name__)

    # Initialize database
    db.init_app(app)

    # Initialize event producer (Kafka)
    event_producer.init_app(app)

    # Register blueprints
    app.register_blueprint(pages_bp)      # Page routes (/, /lesson, /api-explorer)
    app.register_blueprint(orders_bp)     # /api/orders
    app.register_blueprint(cart_bp)       # /api/cart, /api/checkout
    app.register_blueprint(auth_bp)       # /api/auth/password-reset/*
    app.register_blueprint(health_bp)     # /health

    return app


# Create application instance
app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
