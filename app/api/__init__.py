"""
API Layer

Contains Flask blueprints for HTTP endpoints organized by domain.
"""

from .orders import orders_bp
from .cart import cart_bp
from .auth import auth_bp
from .health import health_bp
from .pages import pages_bp

__all__ = ["orders_bp", "cart_bp", "auth_bp", "health_bp", "pages_bp"]
