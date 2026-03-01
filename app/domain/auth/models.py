"""
Auth Domain Models

Defines user and password reset token structures.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional
import secrets


@dataclass
class User:
    """
    User Entity

    Represents a user account.
    """

    id: str
    email: str
    password: str  # In production, this would be hashed
    name: str
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "password": self.password,
            "name": self.name,
            "created_at": self.created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        return cls(
            id=data["id"],
            email=data["email"],
            password=data["password"],
            name=data.get("name", ""),
            created_at=datetime.fromisoformat(data["created_at"]) if isinstance(data.get("created_at"), str) else data.get("created_at", datetime.utcnow())
        )


@dataclass
class PasswordResetToken:
    """
    Password Reset Token Entity

    Represents a token for password reset.
    """

    token: str
    email: str
    used: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)

    @classmethod
    def create(cls, email: str) -> "PasswordResetToken":
        """
        Factory method to create a new reset token.

        Args:
            email: User's email

        Returns:
            New PasswordResetToken instance
        """
        return cls(
            token=secrets.token_urlsafe(32),
            email=email
        )

    def mark_used(self) -> None:
        """Mark the token as used."""
        self.used = True

    def is_valid(self) -> bool:
        """Check if token is valid (not used)."""
        return not self.used

    def to_dict(self) -> dict:
        return {
            "token": self.token,
            "email": self.email,
            "used": self.used,
            "created_at": self.created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: dict) -> "PasswordResetToken":
        return cls(
            token=data["token"],
            email=data["email"],
            used=data.get("used", False),
            created_at=datetime.fromisoformat(data["created_at"]) if isinstance(data.get("created_at"), str) else data.get("created_at", datetime.utcnow())
        )
