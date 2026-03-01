"""
Auth API Routes

HTTP endpoints for authentication and password reset.
"""

from flask import Blueprint, request, jsonify

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def get_auth_service():
    """Lazy initialization of AuthService."""
    from app.domain.auth import AuthService
    return AuthService()


@auth_bp.route("/password-reset/request", methods=["POST"])
def request_password_reset():
    """
    POST /api/auth/password-reset/request - Request password reset

    Request Body:
        - email: User's email address

    Note: Always returns success for security (doesn't reveal if email exists).
    """
    data = request.get_json()

    if not data or "email" not in data:
        return jsonify({"error": "Email is required"}), 400

    result = get_auth_service().request_password_reset(data["email"])
    return jsonify(result)


@auth_bp.route("/password-reset/validate", methods=["GET"])
def validate_reset_token():
    """
    GET /api/auth/password-reset/validate - Validate reset token

    Query Parameters:
        - token: Reset token
    """
    token = request.args.get("token")

    if not token:
        return jsonify({"error": "Token is required"}), 400

    result = get_auth_service().validate_reset_token(token)

    if not result.get("valid"):
        return jsonify(result), 400

    return jsonify(result)


@auth_bp.route("/password-reset/confirm", methods=["POST"])
def confirm_password_reset():
    """
    POST /api/auth/password-reset/confirm - Set new password

    Request Body:
        - token: Reset token
        - new_password: New password
        - confirm_password: Password confirmation
    """
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body required"}), 400

    required_fields = ["token", "new_password", "confirm_password"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    result = get_auth_service().confirm_password_reset(
        token=data["token"],
        new_password=data["new_password"],
        confirm_password=data["confirm_password"]
    )

    if not result.get("success"):
        return jsonify({"error": result.get("error")}), 400

    return jsonify({
        "message": result["message"],
        "email": result["email"]
    })
