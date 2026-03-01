"""
Auth Repositories

Data access layer for users and password reset tokens.
"""

from typing import Optional
from app.infrastructure import db
from .models import User, PasswordResetToken


class UserRepository:
    """
    Repository for User persistence.
    """

    def __init__(self):
        self.collection = db.users
        self._ensure_demo_user()

    def _ensure_demo_user(self):
        """Ensure demo user exists."""
        if not self.collection.find_one({"email": "user@example.com"}):
            demo_user = User(
                id="usr_001",
                email="user@example.com",
                password="hashed_password_123",
                name="Demo User"
            )
            self.collection.insert_one(demo_user.to_dict())

    def find_by_email(self, email: str) -> Optional[User]:
        """
        Find user by email.

        Args:
            email: User's email

        Returns:
            User if found, None otherwise
        """
        doc = self.collection.find_one({"email": email})
        if doc:
            return User.from_dict(doc)
        return None

    def update_password(self, email: str, new_password: str) -> bool:
        """
        Update user's password.

        Args:
            email: User's email
            new_password: New password (should be hashed in production)

        Returns:
            True if updated
        """
        result = self.collection.update_one(
            {"email": email},
            {"$set": {"password": f"hashed_{new_password}"}}
        )
        return result.modified_count > 0


class PasswordResetRepository:
    """
    Repository for PasswordResetToken persistence.
    """

    def __init__(self):
        self.collection = db.password_reset_tokens

    def save(self, token: PasswordResetToken) -> PasswordResetToken:
        """
        Save a password reset token.

        Args:
            token: Token to save

        Returns:
            Saved token
        """
        self.collection.insert_one(token.to_dict())
        return token

    def find_by_token(self, token: str) -> Optional[PasswordResetToken]:
        """
        Find a reset token.

        Args:
            token: Token string

        Returns:
            PasswordResetToken if found
        """
        doc = self.collection.find_one({"token": token})
        if doc:
            return PasswordResetToken.from_dict(doc)
        return None

    def mark_used(self, token: str) -> bool:
        """
        Mark a token as used.

        Args:
            token: Token string

        Returns:
            True if updated
        """
        result = self.collection.update_one(
            {"token": token},
            {"$set": {"used": True}}
        )
        return result.modified_count > 0

    def count_pending(self) -> int:
        """Count unused tokens."""
        return self.collection.count_documents({"used": False})
