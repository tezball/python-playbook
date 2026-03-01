"""
Integration Tests for Auth API

Tests the password reset endpoints.
"""

import pytest
import json


class TestPasswordResetAPI:
    """Integration tests for /api/auth/password-reset endpoints."""

    def test_request_reset_success(self, client):
        """Test requesting a password reset."""
        response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert "message" in data
        assert "demo_token" in data  # Demo mode returns token

    def test_request_reset_missing_email(self, client):
        """Test requesting reset without email."""
        response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({}),
            content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data["error"] == "Email is required"

    def test_validate_token_success(self, client):
        """Test validating a reset token."""
        # First request a reset
        request_response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )
        token = json.loads(request_response.data)["demo_token"]

        # Validate the token
        response = client.get(f"/api/auth/password-reset/validate?token={token}")

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["valid"] is True
        assert data["email"] == "user@example.com"

    def test_validate_token_invalid(self, client):
        """Test validating an invalid token."""
        response = client.get("/api/auth/password-reset/validate?token=invalid_token")

        assert response.status_code == 400
        data = json.loads(response.data)
        assert data["valid"] is False

    def test_validate_token_missing(self, client):
        """Test validating without providing token."""
        response = client.get("/api/auth/password-reset/validate")

        assert response.status_code == 400

    def test_confirm_reset_success(self, client):
        """Test confirming password reset."""
        # Request reset
        request_response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )
        token = json.loads(request_response.data)["demo_token"]

        # Confirm reset
        response = client.post(
            "/api/auth/password-reset/confirm",
            data=json.dumps({
                "token": token,
                "new_password": "newSecurePassword123",
                "confirm_password": "newSecurePassword123"
            }),
            content_type="application/json"
        )

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["message"] == "Password reset successful"

    def test_confirm_reset_passwords_mismatch(self, client):
        """Test confirming with mismatched passwords."""
        # Request reset
        request_response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )
        token = json.loads(request_response.data)["demo_token"]

        # Confirm with mismatched passwords
        response = client.post(
            "/api/auth/password-reset/confirm",
            data=json.dumps({
                "token": token,
                "new_password": "password123",
                "confirm_password": "different456"
            }),
            content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "match" in data["error"].lower()

    def test_confirm_reset_password_too_short(self, client):
        """Test confirming with short password."""
        # Request reset
        request_response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )
        token = json.loads(request_response.data)["demo_token"]

        # Confirm with short password
        response = client.post(
            "/api/auth/password-reset/confirm",
            data=json.dumps({
                "token": token,
                "new_password": "short",
                "confirm_password": "short"
            }),
            content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "8 characters" in data["error"]

    def test_confirm_reset_token_already_used(self, client):
        """Test that token can only be used once."""
        # Request reset
        request_response = client.post(
            "/api/auth/password-reset/request",
            data=json.dumps({"email": "user@example.com"}),
            content_type="application/json"
        )
        token = json.loads(request_response.data)["demo_token"]

        # Use token once
        client.post(
            "/api/auth/password-reset/confirm",
            data=json.dumps({
                "token": token,
                "new_password": "newPassword123",
                "confirm_password": "newPassword123"
            }),
            content_type="application/json"
        )

        # Try to use again
        response = client.post(
            "/api/auth/password-reset/confirm",
            data=json.dumps({
                "token": token,
                "new_password": "anotherPassword",
                "confirm_password": "anotherPassword"
            }),
            content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "used" in data["error"].lower()
