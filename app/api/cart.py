"""
Cart API Routes

HTTP endpoints for shopping cart and checkout.
"""

from flask import Blueprint, request, jsonify

cart_bp = Blueprint("cart", __name__, url_prefix="/api")


def get_cart_service():
    """Lazy initialization of CartService."""
    from app.domain.cart import CartService
    return CartService()


@cart_bp.route("/cart", methods=["GET"])
def get_cart():
    """
    GET /api/cart - Get current cart contents

    Headers:
        - X-Session-ID: Session identifier
    """
    session_id = request.headers.get("X-Session-ID", "default")
    cart = get_cart_service().get_cart(session_id)
    return jsonify(cart)


@cart_bp.route("/cart/items", methods=["POST"])
def add_to_cart():
    """
    POST /api/cart/items - Add item to cart

    Headers:
        - X-Session-ID: Session identifier

    Request Body:
        - product_id: Product identifier
        - name: Product name
        - quantity: Number of items
        - price: Unit price
    """
    session_id = request.headers.get("X-Session-ID", "default")
    data = request.get_json()

    if not data or "product_id" not in data:
        return jsonify({"error": "product_id is required"}), 400

    cart = get_cart_service().add_item(session_id, data)
    return jsonify(cart), 201


@cart_bp.route("/cart/items/<product_id>", methods=["DELETE"])
def remove_from_cart(product_id):
    """
    DELETE /api/cart/items/<product_id> - Remove item from cart

    Headers:
        - X-Session-ID: Session identifier
    """
    session_id = request.headers.get("X-Session-ID", "default")
    cart = get_cart_service().remove_item(session_id, product_id)

    if cart is None:
        return jsonify({"error": "Cart not found"}), 404

    return jsonify(cart)


@cart_bp.route("/checkout", methods=["POST"])
def checkout():
    """
    POST /api/checkout - Complete checkout

    Headers:
        - X-Session-ID: Session identifier

    Request Body:
        - shipping_address: Shipping details
        - payment_method: Payment information
        - customer_email: Customer email
    """
    session_id = request.headers.get("X-Session-ID", "default")
    data = request.get_json()

    if not data:
        return jsonify({"error": "Checkout details required"}), 400

    required_fields = ["shipping_address", "payment_method", "customer_email"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    result = get_cart_service().checkout(
        session_id=session_id,
        shipping_address=data["shipping_address"],
        payment_method=data["payment_method"],
        customer_email=data["customer_email"]
    )

    if not result:
        return jsonify({"error": "Cart is empty"}), 400

    return jsonify(result), 201
