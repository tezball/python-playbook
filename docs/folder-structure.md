# Python Flask Project Folder Structure

This document explains the Domain-Driven Design (DDD) folder structure used in this project.

## This Project's Structure

```
python-playbook/
├── app/                          # Application package
│   ├── __init__.py               # Package initialization
│   ├── main.py                   # Flask app factory and entry point
│   │
│   ├── api/                      # API Layer - HTTP endpoints
│   │   ├── __init__.py           # Blueprint exports
│   │   ├── orders.py             # Order endpoints
│   │   ├── cart.py               # Cart & checkout endpoints
│   │   ├── auth.py               # Auth & password reset endpoints
│   │   ├── health.py             # Health check endpoint
│   │   └── pages.py              # HTML page routes
│   │
│   ├── domain/                   # Domain Layer - Business logic
│   │   ├── __init__.py
│   │   ├── orders/               # Orders domain
│   │   │   ├── __init__.py
│   │   │   ├── models.py         # Order, OrderItem entities
│   │   │   ├── repository.py     # Data access
│   │   │   └── service.py        # Business logic
│   │   ├── cart/                 # Cart domain
│   │   │   ├── __init__.py
│   │   │   ├── models.py         # Cart, CartItem entities
│   │   │   ├── repository.py     # Data access
│   │   │   └── service.py        # Business logic
│   │   └── auth/                 # Auth domain
│   │       ├── __init__.py
│   │       ├── models.py         # User, PasswordResetToken entities
│   │       ├── repository.py     # Data access
│   │       └── service.py        # Business logic
│   │
│   ├── infrastructure/           # Infrastructure Layer
│   │   ├── __init__.py
│   │   ├── database.py           # MongoDB connection
│   │   ├── events.py             # Kafka event producer
│   │   └── consumer.py           # Kafka event consumer worker
│   │
│   ├── templates/                # HTML templates (Jinja2)
│   │   ├── base.html             # Common layout with nav
│   │   ├── home.html             # Home page
│   │   ├── lesson.html           # HTTP lesson page
│   │   └── api_explorer.html     # API testing page
│   │
│   └── static/                   # Static files (CSS, JS, images)
│
├── docs/                         # Documentation
│   └── folder-structure.md       # This file
│
├── docker-compose.yml            # Docker services (Flask + MongoDB)
├── Dockerfile                    # Docker build instructions
├── requirements.txt              # Python dependencies
├── start.sh                      # Startup script
└── README.md                     # Project documentation
```

## Domain-Driven Design (DDD) Layers

### 1. API Layer (`app/api/`)

The API layer handles HTTP requests and responses. It contains Flask blueprints that:
- Parse incoming requests
- Validate input data
- Call the appropriate service methods
- Format and return responses

```python
# Example: app/api/orders.py
from flask import Blueprint, request, jsonify
from app.domain.orders import OrderService

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")
order_service = OrderService()

@orders_bp.route("", methods=["POST"])
def create_order():
    data = request.get_json()
    order = order_service.create_order(...)
    return jsonify(order), 201
```

**Key principle**: The API layer should be thin - no business logic here.

### 2. Domain Layer (`app/domain/`)

The domain layer contains the core business logic, organized by domain:

#### Models (`models.py`)
Define the shape of your data using dataclasses:

```python
@dataclass
class Order:
    order_id: str
    items: list[OrderItem]
    status: str = "pending"

    def update_status(self, new_status: str) -> None:
        self.status = new_status
```

#### Repository (`repository.py`)
Handle data persistence (database operations):

```python
class OrderRepository:
    def find_by_id(self, order_id: str) -> Optional[Order]:
        doc = self.collection.find_one({"order_id": order_id})
        return Order.from_dict(doc) if doc else None

    def save(self, order: Order) -> Order:
        self.collection.insert_one(order.to_dict())
        return order
```

#### Service (`service.py`)
Implement business logic:

```python
class OrderService:
    def __init__(self):
        self.repository = OrderRepository()

    def create_order(self, items, shipping_address, email) -> dict:
        order = Order.create(items, shipping_address, email)
        self.repository.save(order)
        return order.to_dict()
```

### 3. Infrastructure Layer (`app/infrastructure/`)

The infrastructure layer handles external concerns:
- Database connections
- External API clients
- Message queues
- File storage

```python
# Example: app/infrastructure/database.py
class Database:
    def init_app(self, app):
        self._client = MongoClient(os.environ.get("MONGO_URI"))
        self._db = self._client.get_database()

    def health_check(self) -> dict:
        self._client.admin.command("ping")
        return {"status": "healthy", "connected": True}
```

#### Event Producer (`events.py`)
Publishes domain events to Kafka:

```python
class EventProducer:
    TOPIC_ORDERS = "ecommerce.orders"

    def publish(self, topic: str, event_type: str, data: dict) -> bool:
        event = {
            "event_type": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        }
        self._producer.send(topic, value=event)

    def order_created(self, order: dict) -> bool:
        return self.publish(self.TOPIC_ORDERS, "order.created", order)
```

#### Event Consumer (`consumer.py`)
Processes domain events from Kafka:

```python
class EventConsumer:
    TOPICS = ["ecommerce.orders", "ecommerce.cart"]

    def _register_handlers(self):
        self.handlers = {
            "order.created": self._handle_order_created,
            "checkout.completed": self._handle_checkout_completed,
        }

    def _handle_order_created(self, data, timestamp):
        # Send confirmation email, update inventory, etc.
        pass
```

## Why This Structure?

### Separation of Concerns

| Layer | Responsibility | Dependencies |
|-------|---------------|--------------|
| API | HTTP handling | Domain |
| Domain | Business logic | Infrastructure |
| Infrastructure | External services | None |

### Benefits

1. **Testability**: Each layer can be tested independently
2. **Maintainability**: Changes to one layer don't affect others
3. **Scalability**: Easy to add new domains or endpoints
4. **Clarity**: Clear boundaries make code easier to navigate

### Data Flow

```
HTTP Request
    ↓
API Layer (Blueprint)
    ↓
Domain Layer (Service)
    ↓
Domain Layer (Repository)
    ↓
Infrastructure (Database)
    ↓
MongoDB
```

## Key DDD Concepts

### Entity
An object with a unique identity that persists over time:
```python
@dataclass
class Order:
    order_id: str  # Unique identifier
    # ... other fields
```

### Value Object
An object defined by its attributes, not identity:
```python
@dataclass
class ShippingAddress:
    street: str
    city: str
    state: str
    zip: str
```

### Repository
Abstracts data persistence:
```python
class OrderRepository:
    def find_by_id(self, id) -> Order
    def save(self, order) -> Order
    def delete(self, id) -> bool
```

### Service
Orchestrates business operations:
```python
class OrderService:
    def create_order(...) -> Order
    def cancel_order(id) -> bool
```

## Flask Blueprints

Blueprints organize routes by feature:

```python
# Define blueprint
orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")

# Register in main.py
app.register_blueprint(orders_bp)
```

Routes are then prefixed automatically:
- `@orders_bp.route("")` → `/api/orders`
- `@orders_bp.route("/<id>")` → `/api/orders/<id>`

## MongoDB Integration

### Connection
```python
from pymongo import MongoClient

client = MongoClient("mongodb://mongodb:27017/ecommerce")
db = client.get_database()
```

### Collections
```python
db.orders          # Orders collection
db.carts           # Carts collection
db.users           # Users collection
```

### Common Operations
```python
# Insert
db.orders.insert_one(order.to_dict())

# Find one
doc = db.orders.find_one({"order_id": id})

# Find many
cursor = db.orders.find({"status": "pending"}).limit(10)

# Update
db.orders.update_one({"order_id": id}, {"$set": {"status": "shipped"}})

# Delete
db.orders.delete_one({"order_id": id})
```

## Adding a New Domain

To add a new domain (e.g., "products"):

1. Create folder: `app/domain/products/`
2. Add files:
   - `__init__.py` - exports
   - `models.py` - Product entity
   - `repository.py` - data access
   - `service.py` - business logic
3. Create API: `app/api/products.py`
4. Register blueprint in `main.py`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGO_URI` | MongoDB connection string | `mongodb://localhost:27017/ecommerce` |
| `KAFKA_BOOTSTRAP_SERVERS` | Kafka broker address | `localhost:9092` |
| `FLASK_ENV` | Flask environment | `development` |
| `FLASK_DEBUG` | Enable debug mode | `0` |
