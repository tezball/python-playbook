# Testing Guide

This document explains the testing setup and how to run tests for the Flask E-Commerce Demo.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Shared fixtures
├── unit/                    # Unit tests
│   ├── __init__.py
│   └── test_order_models.py # Domain model tests
└── integration/             # Integration tests
    ├── __init__.py
    ├── test_orders_api.py   # Orders endpoint tests
    ├── test_cart_api.py     # Cart & checkout tests
    ├── test_auth_api.py     # Password reset tests
    └── test_health_api.py   # Health check tests
```

## Running Tests

### Install Test Dependencies

```bash
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest
```

### Run with Verbose Output

```bash
pytest -v
```

### Run Specific Test File

```bash
pytest tests/unit/test_order_models.py
pytest tests/integration/test_orders_api.py
```

### Run Specific Test Class

```bash
pytest tests/integration/test_orders_api.py::TestOrdersAPI
```

### Run Specific Test

```bash
pytest tests/integration/test_orders_api.py::TestOrdersAPI::test_create_order_success
```

### Run with Coverage

```bash
pytest --cov=app --cov-report=html
```

This generates a coverage report in `htmlcov/index.html`.

## Test Types

### Unit Tests

Unit tests test individual components in isolation:

```python
# tests/unit/test_order_models.py
class TestOrder:
    def test_create_order_factory(self):
        """Test creating an Order using factory method."""
        order = Order.create(items, address, email)
        assert order.order_id.startswith("ord_")
```

**What to unit test:**
- Domain models (Order, Cart, etc.)
- Business logic in services
- Utility functions

### Integration Tests

Integration tests test the full request/response cycle:

```python
# tests/integration/test_orders_api.py
class TestOrdersAPI:
    def test_create_order_success(self, client, sample_order_data):
        """Test creating an order via API."""
        response = client.post(
            "/api/orders",
            data=json.dumps(sample_order_data),
            content_type="application/json"
        )
        assert response.status_code == 201
```

**What to integration test:**
- API endpoints
- Request validation
- Response formats
- Error handling

## Fixtures

Fixtures are defined in `conftest.py` and available to all tests:

### `app`
Creates a Flask app configured for testing with a mock MongoDB.

### `client`
Creates a test client for making HTTP requests.

### `sample_order_data`
Sample valid order data for testing.

### `sample_cart_item`
Sample valid cart item for testing.

### `sample_checkout_data`
Sample valid checkout data for testing.

## Mock Database

Tests use `mongomock` instead of a real MongoDB:

```python
@pytest.fixture
def app():
    from app.main import create_app
    from app.infrastructure import db

    application = create_app()

    # Use mock MongoDB
    mock_client = mongomock.MongoClient()
    db._client = mock_client
    db._db = mock_client.test_ecommerce

    yield application
```

This allows tests to:
- Run without MongoDB installed
- Run fast (in-memory)
- Be isolated (fresh database each test)

## Writing New Tests

### 1. Choose the Right Location

- **Unit tests** → `tests/unit/`
- **Integration tests** → `tests/integration/`

### 2. Follow Naming Conventions

```python
# File: test_<feature>.py
# Class: Test<Feature>
# Method: test_<behavior>

class TestOrdersAPI:
    def test_create_order_success(self):
        ...

    def test_create_order_missing_fields(self):
        ...
```

### 3. Use Fixtures

```python
def test_example(self, client, sample_order_data):
    response = client.post("/api/orders", data=json.dumps(sample_order_data))
```

### 4. Test Both Success and Error Cases

```python
def test_create_order_success(self, client, sample_order_data):
    response = client.post(...)
    assert response.status_code == 201

def test_create_order_missing_fields(self, client):
    response = client.post(..., data=json.dumps({}))
    assert response.status_code == 400
```

## Example Test Patterns

### Testing CRUD Operations

```python
def test_create(self, client, data):
    response = client.post("/api/resource", data=json.dumps(data))
    assert response.status_code == 201

def test_read(self, client):
    # Create first, then read
    create_resp = client.post(...)
    id = json.loads(create_resp.data)["id"]

    response = client.get(f"/api/resource/{id}")
    assert response.status_code == 200

def test_update(self, client):
    # Create, then update
    ...
    response = client.patch(f"/api/resource/{id}", data=json.dumps(updates))
    assert response.status_code == 200

def test_delete(self, client):
    # Create, then delete
    ...
    response = client.delete(f"/api/resource/{id}")
    assert response.status_code == 204
```

### Testing Error Handling

```python
def test_not_found(self, client):
    response = client.get("/api/resource/nonexistent")
    assert response.status_code == 404
    assert json.loads(response.data)["error"] == "Resource not found"

def test_validation_error(self, client):
    response = client.post("/api/resource", data=json.dumps({"invalid": "data"}))
    assert response.status_code == 400
```

## Running Tests in Docker

```bash
# Build image with test dependencies
docker compose build

# Run tests in container
docker compose run --rm flask-app pytest
```
