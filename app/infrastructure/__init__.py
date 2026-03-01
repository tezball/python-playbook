"""
Infrastructure Layer

Contains external service integrations like database connections,
message queues, external APIs, etc.
"""

from .database import Database, db

__all__ = ["Database", "db"]
