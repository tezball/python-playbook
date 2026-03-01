"""
Orders API Routes

HTTP endpoints for order management.
"""

from flask import Blueprint, request, jsonify

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


def get_order_service():
    """Lazy initialization of OrderService."""
    from app.domain.orders import OrderService
    return OrderService()


@orders_bp.route("", methods=["GET"])
def list_orders():
    """
    GET /api/orders - List all orders

    Query Parameters:
        - status: Filter by order status
        - limit: Maximum number of orders (default: 10)
    """
    status_filter = request.args.get("status")
    limit = request.args.get("limit", 10, type=int)

    result = get_order_service().list_orders(status=status_filter, limit=limit)
    return jsonify(result)


@orders_bp.route("", methods=["POST"])
def create_order():
    """
    POST /api/orders - Create a new order

    Request Body:
        - items: Array of order items
        - shipping_address: Shipping details
        - customer_email: Customer's email
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    required_fields = ["items", "shipping_address", "customer_email"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    order = get_order_service().create_order(
        items=data["items"],
        shipping_address=data["shipping_address"],
        customer_email=data["customer_email"]
    )

    return jsonify(order), 201


@orders_bp.route("/<order_id>", methods=["GET"])
def get_order(order_id):
    """
    GET /api/orders/<order_id> - Get order by ID
    """
    order = get_order_service().get_order(order_id)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    return jsonify(order)


@orders_bp.route("/<order_id>", methods=["PUT"])
def update_order(order_id):
    """
    PUT /api/orders/<order_id> - Replace entire order
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    order = get_order_service().update_order(order_id, data)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    return jsonify(order)


@orders_bp.route("/<order_id>", methods=["PATCH"])
def patch_order(order_id):
    """
    PATCH /api/orders/<order_id> - Partially update order
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    order = get_order_service().patch_order(order_id, data)

    if not order:
        return jsonify({"error": "Order not found"}), 404

    return jsonify(order)


@orders_bp.route("/<order_id>", methods=["DELETE"])
def delete_order(order_id):
    """
    DELETE /api/orders/<order_id> - Delete an order
    """
    deleted = get_order_service().delete_order(order_id)

    if not deleted:
        return jsonify({"error": "Order not found"}), 404

    return "", 204
