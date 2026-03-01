"""
Infrastructure Layer

Contains external service integrations like database connections,
message queues, external APIs, etc.
"""

from .database import Database, db
from .events import EventProducer, event_producer

__all__ = ["Database", "db", "EventProducer", "event_producer"]
