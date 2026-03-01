"""
Health Check API

HTTP endpoint for application health status.
"""

from flask import Blueprint, jsonify
from datetime import datetime

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health_check():
    """
    GET /health - Application health check

    Returns comprehensive health status including:
        - Overall application status
        - Database connection status
        - Service metrics
    """
    from app.infrastructure import db
    from app.domain.orders import OrderService
    from app.domain.cart import CartService
    from app.domain.auth import AuthService

    # Check database health
    db_health = db.health_check()

    # Get service stats
    order_stats = OrderService().get_stats()
    cart_stats = CartService().get_stats()
    auth_stats = AuthService().get_stats()

    # Determine overall health
    overall_status = "healthy" if db_health["connected"] else "degraded"

    return jsonify({
        "status": overall_status,
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_health,
        "metrics": {
            "orders": order_stats,
            "carts": cart_stats,
            "auth": auth_stats
        }
    })
