"""
Page Routes

HTTP endpoints for serving HTML pages.
"""

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def home_page():
    """
    GET / - Render home page
    """
    return render_template("home.html", active_page="home")


@pages_bp.route("/lesson")
def lesson_page():
    """
    GET /lesson - Render HTTP methods lesson
    """
    return render_template("lesson.html", active_page="lesson")


@pages_bp.route("/api-explorer")
def api_explorer_page():
    """
    GET /api-explorer - Render API explorer
    """
    return render_template("api_explorer.html", active_page="api-explorer")


@pages_bp.route("/demo/order")
def demo_order_page():
    """
    GET /demo/order - Interactive order creation demo
    """
    return render_template("demo_order.html", active_page="demo-order")


@pages_bp.route("/demo/cart")
def demo_cart_page():
    """
    GET /demo/cart - Interactive cart and checkout demo
    """
    return render_template("demo_cart.html", active_page="demo-cart")


@pages_bp.route("/demo/reset")
def demo_reset_page():
    """
    GET /demo/reset - Interactive password reset demo
    """
    return render_template("demo_reset.html", active_page="demo-reset")
