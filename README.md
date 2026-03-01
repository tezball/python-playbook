# Flask E-Commerce API Learning Project

A hands-on learning project demonstrating Python Flask, MongoDB, and Domain-Driven Design (DDD) through real-world e-commerce use cases.

## Prerequisites

- Docker
- Docker Compose

## Quick Start

```bash
# Start the application (opens browser automatically)
./start.sh

# Or manually with docker compose
docker compose up -d --build
```

The application will be available at **http://localhost:5000**

## Available Commands

```bash
./start.sh start    # Start the application (default)
./start.sh stop     # Stop the application
./start.sh restart  # Restart the application
./start.sh logs     # View application logs
./start.sh build    # Rebuild the Docker image
```

## Architecture

This project uses **Domain-Driven Design (DDD)** with three layers:

```
┌─────────────────────────────────────┐
│           API Layer                 │  ← HTTP endpoints (Flask Blueprints)
├─────────────────────────────────────┤
│         Domain Layer                │  ← Business logic (Services, Models)
├─────────────────────────────────────┤
│      Infrastructure Layer           │  ← Database, external services
└─────────────────────────────────────┘
```

### Project Structure

```
app/
├── api/                    # HTTP endpoints
│   ├── orders.py           # Order CRUD endpoints
│   ├── cart.py             # Cart & checkout
│   ├── auth.py             # Password reset
│   └── health.py           # Health check
├── domain/                 # Business logic
│   ├── orders/             # Order domain
│   ├── cart/               # Cart domain
│   └── auth/               # Auth domain
├── infrastructure/         # External services
│   └── database.py         # MongoDB connection
└── templates/              # HTML pages
```

See [docs/folder-structure.md](docs/folder-structure.md) for detailed documentation.

## API Endpoints

### Health Check
- `GET /health` - Application and database health status

### Orders API
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/orders` | List all orders |
| POST | `/api/orders` | Create a new order |
| GET | `/api/orders/{id}` | Get order by ID |
| PUT | `/api/orders/{id}` | Replace entire order |
| PATCH | `/api/orders/{id}` | Update order fields |
| DELETE | `/api/orders/{id}` | Delete an order |

### Shopping Cart
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/cart` | Get cart contents |
| POST | `/api/cart/items` | Add item to cart |
| DELETE | `/api/cart/items/{product_id}` | Remove item from cart |
| POST | `/api/checkout` | Complete checkout |

### Password Reset
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/password-reset/request` | Request password reset |
| GET | `/api/auth/password-reset/validate` | Validate reset token |
| POST | `/api/auth/password-reset/confirm` | Set new password |

## Example Usage

### Create an Order

```bash
curl -X POST http://localhost:5000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "items": [{"product_id": "prod_001", "name": "Widget", "quantity": 2, "price": 29.99}],
    "shipping_address": {"street": "123 Main St", "city": "Springfield", "state": "IL", "zip": "62701"},
    "customer_email": "customer@example.com"
  }'
```

### Check Health (with MongoDB status)

```bash
curl http://localhost:5000/health
```

Response:
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000000",
  "database": {
    "status": "healthy",
    "connected": true,
    "version": "7.0.0",
    "database": "ecommerce"
  },
  "metrics": {
    "orders": {"total_orders": 5, "pending": 2},
    "carts": {"active_carts": 3},
    "auth": {"pending_resets": 1}
  }
}
```

### Complete Checkout Flow

```bash
# Add to cart
curl -X POST http://localhost:5000/api/cart/items \
  -H "Content-Type: application/json" \
  -H "X-Session-ID: my-session" \
  -d '{"product_id": "prod_001", "name": "Headphones", "quantity": 1, "price": 79.99}'

# View cart
curl -H "X-Session-ID: my-session" http://localhost:5000/api/cart

# Checkout
curl -X POST http://localhost:5000/api/checkout \
  -H "Content-Type: application/json" \
  -H "X-Session-ID: my-session" \
  -d '{
    "shipping_address": {"street": "123 Main St", "city": "Springfield", "state": "IL", "zip": "62701"},
    "payment_method": "4242424242424242",
    "customer_email": "test@example.com"
  }'
```

## Web Interface

| Page | URL | Description |
|------|-----|-------------|
| Home | `/` | Project overview and quick start |
| HTTP Lesson | `/lesson` | Interactive HTTP methods tutorial |
| API Explorer | `/api-explorer` | Test endpoints in browser |

## Tech Stack

- **Python 3.12** - Programming language
- **Flask 3.0** - Web framework
- **MongoDB 7.0** - Database
- **PyMongo** - MongoDB driver
- **Apache Kafka** - Message queue for event-driven architecture
- **kafka-python** - Kafka client library
- **Gunicorn** - WSGI server
- **Docker** - Containerization

## Testing

The project includes comprehensive tests using pytest.

### Run Tests

```bash
# Install dependencies
pip install -r requirements.txt

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html
```

### Test Structure

```
tests/
├── conftest.py              # Shared fixtures (app, client, sample data)
├── unit/                    # Unit tests for domain models
│   └── test_order_models.py
└── integration/             # API endpoint tests
    ├── test_orders_api.py
    ├── test_cart_api.py
    ├── test_auth_api.py
    └── test_health_api.py
```

See [docs/testing.md](docs/testing.md) for detailed testing documentation.

## Event-Driven Architecture

This project uses **Apache Kafka** for event-driven communication between services.

### Event Topics

| Topic | Description |
|-------|-------------|
| `ecommerce.orders` | Order lifecycle events |
| `ecommerce.cart` | Cart and checkout events |
| `ecommerce.auth` | Authentication events |
| `ecommerce.notifications` | Email/notification events |

### Events Published

| Event Type | When Published |
|------------|----------------|
| `order.created` | New order is created |
| `order.updated` | Order is modified |
| `order.status_changed` | Order status changes |
| `order.deleted` | Order is deleted |
| `cart.item_added` | Item added to cart |
| `cart.item_removed` | Item removed from cart |
| `checkout.completed` | Checkout process completes |
| `auth.password_reset_requested` | Password reset initiated |
| `auth.password_reset_completed` | Password successfully reset |

### View Event Consumer Logs

```bash
# View consumer processing events
docker compose logs -f event-consumer
```

## Learning Topics Covered

1. **Domain-Driven Design (DDD)**: Layered architecture with clear boundaries
2. **HTTP Methods**: GET, POST, PUT, PATCH, DELETE
3. **RESTful API Design**: Resource-based URLs, proper status codes
4. **MongoDB**: Document database with PyMongo
5. **Apache Kafka**: Message queue for event-driven architecture
6. **Flask Blueprints**: Modular route organization
7. **Repository Pattern**: Abstracted data access
8. **Service Layer**: Business logic encapsulation
9. **Event-Driven Architecture**: Publish/subscribe pattern with Kafka
10. **Testing**: Unit and integration tests with pytest

## Development

The application runs with hot-reload enabled. Edit files in the `app/` directory and changes will be reflected automatically.

### Without Docker

```bash
# Install dependencies
pip install -r requirements.txt

# Start MongoDB locally
mongod --dbpath /path/to/data

# Run the app
MONGO_URI=mongodb://localhost:27017/ecommerce python -m app.main
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGO_URI` | MongoDB connection string | `mongodb://mongodb:27017/ecommerce` |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka broker address | `kafka:9092` |
| `FLASK_ENV` | Flask environment | `development` |
| `FLASK_DEBUG` | Enable debug mode | `1` |
