"""
Event Consumer

Kafka consumer for processing domain events.
Run as a separate worker process.
"""

import os
import sys
import json
import logging
import signal
import time
from datetime import datetime
from kafka import KafkaConsumer
from kafka.errors import KafkaError

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("event-consumer")

# Graceful shutdown flag
shutdown_flag = False


def signal_handler(signum, frame):
    """Handle shutdown signals."""
    global shutdown_flag
    logger.info("Shutdown signal received, stopping consumer...")
    shutdown_flag = True


class EventConsumer:
    """
    Kafka event consumer for processing domain events.

    Subscribes to topics and routes events to appropriate handlers.
    """

    # Topics to subscribe to
    TOPICS = [
        "ecommerce.orders",
        "ecommerce.cart",
        "ecommerce.auth",
        "ecommerce.notifications"
    ]

    def __init__(self):
        self.consumer = None
        self.handlers = {}
        self._register_handlers()

    def _register_handlers(self):
        """Register event handlers."""
        self.handlers = {
            # Order events
            "order.created": self._handle_order_created,
            "order.updated": self._handle_order_updated,
            "order.status_changed": self._handle_order_status_changed,
            "order.deleted": self._handle_order_deleted,

            # Cart events
            "cart.item_added": self._handle_cart_item_added,
            "cart.item_removed": self._handle_cart_item_removed,
            "checkout.completed": self._handle_checkout_completed,

            # Auth events
            "auth.password_reset_requested": self._handle_password_reset_requested,
            "auth.password_reset_completed": self._handle_password_reset_completed,

            # Notification events
            "notification.email": self._handle_notification_email,
            "notification.order_confirmation": self._handle_order_confirmation,
        }

    def connect(self):
        """Connect to Kafka."""
        bootstrap_servers = os.environ.get(
            "KAFKA_BOOTSTRAP_SERVERS",
            "localhost:9092"
        )

        max_retries = 10
        retry_delay = 5

        for attempt in range(max_retries):
            try:
                self.consumer = KafkaConsumer(
                    *self.TOPICS,
                    bootstrap_servers=bootstrap_servers.split(","),
                    group_id="ecommerce-consumer-group",
                    auto_offset_reset="earliest",
                    enable_auto_commit=True,
                    value_deserializer=lambda m: json.loads(m.decode("utf-8"))
                )
                logger.info(f"Connected to Kafka at {bootstrap_servers}")
                logger.info(f"Subscribed to topics: {self.TOPICS}")
                return True
            except KafkaError as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries}: Failed to connect to Kafka: {e}")
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)

        logger.error("Failed to connect to Kafka after all retries")
        return False

    def process_events(self):
        """Main event processing loop."""
        global shutdown_flag

        if not self.consumer:
            logger.error("Consumer not connected")
            return

        logger.info("Starting event processing loop...")

        while not shutdown_flag:
            try:
                # Poll for messages with timeout
                messages = self.consumer.poll(timeout_ms=1000)

                for topic_partition, records in messages.items():
                    for record in records:
                        self._process_message(record)

            except KafkaError as e:
                logger.error(f"Kafka error: {e}")
                time.sleep(1)
            except Exception as e:
                logger.error(f"Error processing message: {e}")

        logger.info("Event processing loop stopped")

    def _process_message(self, record):
        """Process a single message."""
        try:
            event = record.value
            event_type = event.get("event_type")
            timestamp = event.get("timestamp")
            data = event.get("data", {})

            logger.info(f"Received event: {event_type} from {record.topic}")
            logger.debug(f"Event data: {json.dumps(data, indent=2)}")

            # Find and call handler
            handler = self.handlers.get(event_type)
            if handler:
                handler(data, timestamp)
            else:
                logger.warning(f"No handler for event type: {event_type}")

        except Exception as e:
            logger.error(f"Error processing message: {e}")

    def close(self):
        """Close the consumer."""
        if self.consumer:
            self.consumer.close()
            logger.info("Consumer closed")

    # =========================================================================
    # Order Event Handlers
    # =========================================================================

    def _handle_order_created(self, data: dict, timestamp: str):
        """Handle order.created event."""
        order_id = data.get("order_id")
        customer_email = data.get("customer_email")
        total = data.get("total")

        logger.info(f"[ORDER CREATED] Order {order_id} for {customer_email}, total: ${total}")

        # In a real app, you might:
        # - Send order confirmation email
        # - Update inventory
        # - Notify warehouse
        # - Update analytics

        # Simulate sending order confirmation email
        self._simulate_send_email(
            to=customer_email,
            subject=f"Order Confirmation - {order_id}",
            body=f"Thank you for your order! Your order total is ${total}."
        )

    def _handle_order_updated(self, data: dict, timestamp: str):
        """Handle order.updated event."""
        order = data.get("order", {})
        changes = data.get("changes", {})
        order_id = order.get("order_id")

        logger.info(f"[ORDER UPDATED] Order {order_id} updated: {changes}")

    def _handle_order_status_changed(self, data: dict, timestamp: str):
        """Handle order.status_changed event."""
        order_id = data.get("order_id")
        old_status = data.get("old_status")
        new_status = data.get("new_status")

        logger.info(f"[ORDER STATUS] Order {order_id}: {old_status} -> {new_status}")

        # Send status update notification
        if new_status == "shipped":
            logger.info(f"  -> Would send shipping notification for order {order_id}")
        elif new_status == "delivered":
            logger.info(f"  -> Would send delivery confirmation for order {order_id}")

    def _handle_order_deleted(self, data: dict, timestamp: str):
        """Handle order.deleted event."""
        order_id = data.get("order_id")
        logger.info(f"[ORDER DELETED] Order {order_id} was deleted/cancelled")

    # =========================================================================
    # Cart Event Handlers
    # =========================================================================

    def _handle_cart_item_added(self, data: dict, timestamp: str):
        """Handle cart.item_added event."""
        session_id = data.get("session_id")
        item = data.get("item", {})
        cart_total = data.get("cart_total")

        logger.info(f"[CART ADD] Session {session_id[:8]}...: Added {item.get('name')}, cart total: ${cart_total}")

        # In a real app, you might:
        # - Track analytics
        # - Send abandoned cart reminders later
        # - Update recommendations

    def _handle_cart_item_removed(self, data: dict, timestamp: str):
        """Handle cart.item_removed event."""
        session_id = data.get("session_id")
        product_id = data.get("product_id")
        cart_total = data.get("cart_total")

        logger.info(f"[CART REMOVE] Session {session_id[:8]}...: Removed {product_id}, cart total: ${cart_total}")

    def _handle_checkout_completed(self, data: dict, timestamp: str):
        """Handle checkout.completed event."""
        session_id = data.get("session_id")
        order_id = data.get("order_id")
        total = data.get("total")
        customer_email = data.get("customer_email")

        logger.info(f"[CHECKOUT] Session {session_id[:8]}... completed checkout")
        logger.info(f"  -> Order: {order_id}, Total: ${total}, Customer: {customer_email}")

    # =========================================================================
    # Auth Event Handlers
    # =========================================================================

    def _handle_password_reset_requested(self, data: dict, timestamp: str):
        """Handle auth.password_reset_requested event."""
        email = data.get("email")
        token_prefix = data.get("token_prefix")

        logger.info(f"[PASSWORD RESET REQUESTED] User: {email}, Token: {token_prefix}")

        # Simulate sending password reset email
        self._simulate_send_email(
            to=email,
            subject="Password Reset Request",
            body="Click here to reset your password: [reset link]"
        )

    def _handle_password_reset_completed(self, data: dict, timestamp: str):
        """Handle auth.password_reset_completed event."""
        email = data.get("email")

        logger.info(f"[PASSWORD RESET COMPLETED] User: {email}")

        # Simulate sending confirmation email
        self._simulate_send_email(
            to=email,
            subject="Password Changed Successfully",
            body="Your password has been changed. If you didn't do this, contact support."
        )

    # =========================================================================
    # Notification Handlers
    # =========================================================================

    def _handle_notification_email(self, data: dict, timestamp: str):
        """Handle notification.email event."""
        recipient = data.get("recipient")
        subject = data.get("subject", "Notification")
        body = data.get("body", "")

        logger.info(f"[EMAIL] To: {recipient}, Subject: {subject}")

    def _handle_order_confirmation(self, data: dict, timestamp: str):
        """Handle notification.order_confirmation event."""
        recipient = data.get("recipient")
        order_id = data.get("order_id")

        logger.info(f"[ORDER CONFIRMATION] Sending confirmation to {recipient} for order {order_id}")

    # =========================================================================
    # Utility Methods
    # =========================================================================

    def _simulate_send_email(self, to: str, subject: str, body: str):
        """Simulate sending an email (would integrate with email service in production)."""
        logger.info(f"  [SIMULATED EMAIL]")
        logger.info(f"    To: {to}")
        logger.info(f"    Subject: {subject}")
        logger.info(f"    Body: {body[:50]}...")


def main():
    """Main entry point for consumer worker."""
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    logger.info("=" * 60)
    logger.info("Starting Event Consumer Worker")
    logger.info("=" * 60)

    consumer = EventConsumer()

    if not consumer.connect():
        logger.error("Failed to connect to Kafka, exiting")
        sys.exit(1)

    try:
        consumer.process_events()
    finally:
        consumer.close()

    logger.info("Event Consumer Worker stopped")


if __name__ == "__main__":
    main()
