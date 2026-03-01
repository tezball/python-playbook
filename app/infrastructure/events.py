"""
Event Infrastructure

Kafka producer for publishing domain events.
"""

import os
import json
import logging
from datetime import datetime
from typing import Optional
from kafka import KafkaProducer
from kafka.errors import KafkaError

logger = logging.getLogger(__name__)


class EventProducer:
    """
    Kafka event producer for publishing domain events.

    Implements singleton pattern for shared producer instance.
    """

    _instance = None
    _producer: Optional[KafkaProducer] = None

    # Topic names
    TOPIC_ORDERS = "ecommerce.orders"
    TOPIC_CART = "ecommerce.cart"
    TOPIC_AUTH = "ecommerce.auth"
    TOPIC_NOTIFICATIONS = "ecommerce.notifications"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def init_app(self, app=None):
        """
        Initialize Kafka producer.

        Args:
            app: Flask application (optional)
        """
        bootstrap_servers = os.environ.get(
            "KAFKA_BOOTSTRAP_SERVERS",
            "localhost:9092"
        )

        try:
            self._producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers.split(","),
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
                key_serializer=lambda k: k.encode("utf-8") if k else None,
                acks="all",
                retries=3,
                max_block_ms=5000
            )
            logger.info(f"Kafka producer connected to {bootstrap_servers}")
        except KafkaError as e:
            logger.warning(f"Failed to connect to Kafka: {e}. Events will be logged only.")
            self._producer = None

    @property
    def is_connected(self) -> bool:
        """Check if producer is connected."""
        return self._producer is not None

    def publish(self, topic: str, event_type: str, data: dict, key: str = None) -> bool:
        """
        Publish an event to Kafka.

        Args:
            topic: Kafka topic name
            event_type: Type of event (e.g., 'order.created')
            data: Event payload
            key: Optional message key for partitioning

        Returns:
            True if published successfully, False otherwise
        """
        event = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        }

        # Always log the event
        logger.info(f"Event: {event_type} -> {topic}")
        logger.debug(f"Event data: {json.dumps(data, indent=2)}")

        if not self._producer:
            logger.warning("Kafka not connected. Event logged but not published.")
            return False

        try:
            future = self._producer.send(topic, value=event, key=key)
            # Wait for send to complete (with timeout)
            future.get(timeout=10)
            logger.info(f"Published event {event_type} to {topic}")
            return True
        except KafkaError as e:
            logger.error(f"Failed to publish event: {e}")
            return False

    def flush(self):
        """Flush pending messages."""
        if self._producer:
            self._producer.flush()

    def close(self):
        """Close the producer."""
        if self._producer:
            self._producer.close()

    # =========================================================================
    # Order Events
    # =========================================================================

    def order_created(self, order: dict) -> bool:
        """Publish order.created event."""
        return self.publish(
            topic=self.TOPIC_ORDERS,
            event_type="order.created",
            data=order,
            key=order.get("order_id")
        )

    def order_updated(self, order: dict, changes: dict) -> bool:
        """Publish order.updated event."""
        return self.publish(
            topic=self.TOPIC_ORDERS,
            event_type="order.updated",
            data={"order": order, "changes": changes},
            key=order.get("order_id")
        )

    def order_status_changed(self, order_id: str, old_status: str, new_status: str) -> bool:
        """Publish order.status_changed event."""
        return self.publish(
            topic=self.TOPIC_ORDERS,
            event_type="order.status_changed",
            data={
                "order_id": order_id,
                "old_status": old_status,
                "new_status": new_status
            },
            key=order_id
        )

    def order_deleted(self, order_id: str) -> bool:
        """Publish order.deleted event."""
        return self.publish(
            topic=self.TOPIC_ORDERS,
            event_type="order.deleted",
            data={"order_id": order_id},
            key=order_id
        )

    # =========================================================================
    # Cart Events
    # =========================================================================

    def cart_item_added(self, session_id: str, item: dict, cart_total: float) -> bool:
        """Publish cart.item_added event."""
        return self.publish(
            topic=self.TOPIC_CART,
            event_type="cart.item_added",
            data={
                "session_id": session_id,
                "item": item,
                "cart_total": cart_total
            },
            key=session_id
        )

    def cart_item_removed(self, session_id: str, product_id: str, cart_total: float) -> bool:
        """Publish cart.item_removed event."""
        return self.publish(
            topic=self.TOPIC_CART,
            event_type="cart.item_removed",
            data={
                "session_id": session_id,
                "product_id": product_id,
                "cart_total": cart_total
            },
            key=session_id
        )

    def checkout_completed(self, session_id: str, order: dict) -> bool:
        """Publish checkout.completed event."""
        return self.publish(
            topic=self.TOPIC_CART,
            event_type="checkout.completed",
            data={
                "session_id": session_id,
                "order_id": order.get("order_id"),
                "total": order.get("total"),
                "customer_email": order.get("customer_email")
            },
            key=session_id
        )

    # =========================================================================
    # Auth Events
    # =========================================================================

    def password_reset_requested(self, email: str, token: str) -> bool:
        """Publish auth.password_reset_requested event."""
        return self.publish(
            topic=self.TOPIC_AUTH,
            event_type="auth.password_reset_requested",
            data={
                "email": email,
                "token_prefix": token[:8] + "..."  # Don't log full token
            },
            key=email
        )

    def password_reset_completed(self, email: str) -> bool:
        """Publish auth.password_reset_completed event."""
        return self.publish(
            topic=self.TOPIC_AUTH,
            event_type="auth.password_reset_completed",
            data={"email": email},
            key=email
        )

    # =========================================================================
    # Notification Events
    # =========================================================================

    def send_notification(self, notification_type: str, recipient: str, data: dict) -> bool:
        """Publish notification event for email/SMS/push."""
        return self.publish(
            topic=self.TOPIC_NOTIFICATIONS,
            event_type=f"notification.{notification_type}",
            data={
                "recipient": recipient,
                "notification_type": notification_type,
                **data
            },
            key=recipient
        )


# Global event producer instance
event_producer = EventProducer()
