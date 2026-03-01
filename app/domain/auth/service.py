"""
Auth Service

Business logic for authentication and password reset.
"""

from typing import Optional
from .models import PasswordResetToken
from .repository import UserRepository, PasswordResetRepository
from app.infrastructure import event_producer


class AuthService:
    """
    Service layer for authentication operations.
    """

    def __init__(self):
        self.user_repo = UserRepository()
        self.token_repo = PasswordResetRepository()

    def request_password_reset(self, email: str) -> dict:
        """
        Request a password reset.

        Always returns success for security (doesn't reveal if email exists).

        Args:
            email: User's email

        Returns:
            Response with demo token (in production, would send email)
        """
        # Create token regardless of whether user exists (security best practice)
        token = PasswordResetToken.create(email)
        self.token_repo.save(token)

        # Publish password reset requested event
        event_producer.password_reset_requested(email=email, token=token.token)

        return {
            "message": "If an account exists with this email, a reset link has been sent.",
            "demo_token": token.token,  # Remove in production!
            "demo_reset_url": f"/api/auth/password-reset/confirm?token={token.token}"
        }

    def validate_reset_token(self, token: str) -> dict:
        """
        Validate a reset token.

        Args:
            token: Token string

        Returns:
            Validation result
        """
        reset_token = self.token_repo.find_by_token(token)

        if not reset_token:
            return {"valid": False, "error": "Invalid token"}

        if reset_token.used:
            return {"valid": False, "error": "Token already used"}

        return {"valid": True, "email": reset_token.email}

    def confirm_password_reset(self, token: str, new_password: str,
                                confirm_password: str) -> dict:
        """
        Confirm password reset and set new password.

        Args:
            token: Reset token
            new_password: New password
            confirm_password: Password confirmation

        Returns:
            Result of password reset
        """
        # Validate passwords match
        if new_password != confirm_password:
            return {"success": False, "error": "Passwords do not match"}

        # Validate password length
        if len(new_password) < 8:
            return {"success": False, "error": "Password must be at least 8 characters"}

        # Find and validate token
        reset_token = self.token_repo.find_by_token(token)
        if not reset_token:
            return {"success": False, "error": "Invalid token"}

        if reset_token.used:
            return {"success": False, "error": "Token already used"}

        # Mark token as used
        self.token_repo.mark_used(token)

        # Update password
        self.user_repo.update_password(reset_token.email, new_password)

        # Publish password reset completed event
        event_producer.password_reset_completed(email=reset_token.email)

        return {
            "success": True,
            "message": "Password reset successful",
            "email": reset_token.email
        }

    def get_stats(self) -> dict:
        """Get auth statistics."""
        return {
            "pending_resets": self.token_repo.count_pending()
        }
