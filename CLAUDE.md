# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A food delivery application demonstrating 4 different communication patterns:
- **Feature 1**: Customer Account Management (Request-Response)
- **Feature 2**: Order Tracking (Server-Sent Events)
- **Feature 3**: Driver Location Tracking (Server-Sent Events)
- **Feature 4**: Restaurant Notifications (Redis Pub/Sub)

**Tech Stack**: FastAPI (Python 3.11+), PostgreSQL, Redis, RabbitMQ, Vanilla JavaScript

## Development Commands

### Starting Services

```bash
# Start infrastructure (PostgreSQL, Redis, RabbitMQ)
docker-compose up -d

# Verify services are running
docker-compose ps

# Stop all services
docker-compose down
```

### Running the Application

```bash
# Start backend server (from project root)
cd backend
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Start frontend server
python serve_frontend.py
```

### Database Operations

```bash
# Access PostgreSQL console
docker exec -it haroon_postgres psql -U haroon -d communication_patterns

# Useful PostgreSQL commands:
# \dt - list tables
# \d table_name - describe table schema
# SELECT * FROM users; - query users

# Create/update database tables (run from backend directory)
python create_tables.py

# Initialize database with Alembic (if using migrations)
cd backend
alembic init alembic
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### Testing

```bash
# Run tests (from backend directory)
pytest

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=. --cov-report=html
```

## Architecture Overview

### Directory Structure

```
project1-new/
├── backend/
│   ├── main.py                    # FastAPI app entry point
│   ├── config.py                  # Settings (DB URLs, JWT secret, etc.)
│   ├── database.py                # SQLAlchemy setup, get_db dependency
│   ├── auth.py                    # JWT authentication utilities
│   ├── redis_client.py            # Redis pub/sub functions
│   ├── models/                    # SQLAlchemy ORM models
│   │   ├── user.py               # User, PaymentMethod
│   │   ├── order.py              # Order, OrderItem, OrderStatus enum
│   │   ├── driver.py             # Driver, DriverLocation
│   │   └── restaurant.py         # Restaurant, MenuItem
│   ├── schemas/                   # Pydantic validation schemas
│   │   ├── user.py
│   │   ├── order.py
│   │   ├── driver.py
│   │   └── restaurant.py
│   ├── routers/                   # API route handlers
│   │   ├── auth.py               # /api/v1/auth (register, login)
│   │   ├── account.py            # /api/v1/account (profile, payments)
│   │   ├── orders.py             # /api/v1/orders (CRUD + SSE streaming)
│   │   ├── drivers.py            # /api/v1/drivers (CRUD + SSE streaming)
│   │   └── restaurants.py        # /api/v1/restaurants (CRUD + SSE notifications)
│   └── implementations/           # Reference implementations (see below)
└── frontend/
    ├── index.html                 # Main UI
    ├── css/styles.css
    └── js/app.js
```

### Implementations Folder

The `backend/implementations/` directory contains **reference implementations** organized by feature:
- Each feature has its own isolated folder with complete code (models, schemas, routes, README)
- These serve as documentation and learning resources
- The **active code** used by the application is in the root `/routers/`, `/models/`, `/schemas/` folders
- When modifying features, update both the active code and the reference implementation

### Key Architectural Patterns

**1. Request-Response (Feature 1: Account Management)**
- Traditional HTTP request/response cycle
- Used for: Authentication, profile updates, payment CRUD
- Implementation: Standard FastAPI route handlers
- Example: `routers/auth.py`, `routers/account.py`

**2. Server-Sent Events (Features 2 & 3: Order & Driver Tracking)**
- Unidirectional real-time streaming from server to client
- Used for: Order status updates, driver location tracking
- Implementation: `EventSourceResponse` from `sse-starlette`
- Redis pub/sub bridges status updates to SSE streams
- Example: `routers/orders.py` (endpoint: `/orders/{order_id}/stream`)
- SSE endpoints require token as query parameter (EventSource doesn't support custom headers)

**3. Redis Pub/Sub (Feature 4: Restaurant Notifications)**
- Decoupled event broadcasting
- Used for: Notifying restaurants of new orders in real-time
- Implementation: `redis_client.py` with publish/subscribe functions
- Channels: `restaurant:{restaurant_id}:notifications`

### Database Schema Relationships

```
User 1:N PaymentMethod
User 1:N Order
Restaurant 1:N MenuItem
Restaurant 1:N Order
Order 1:N OrderItem
MenuItem 1:N OrderItem
Driver 1:N DriverLocation
Driver 1:N Order (assigned_driver_id)
```

### Authentication Flow

1. JWT tokens generated on login/register (in `auth.py`)
2. Token contains: `{"sub": user_id, "exp": expiration}`
3. Protected routes use `get_current_user` dependency
4. SSE endpoints accept token as query parameter: `/stream?token=...`
5. Token expiration: 24 hours (configured in `config.py`)

## Important Configuration

### Environment Variables

All settings are in `backend/config.py` using Pydantic Settings:
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `RABBITMQ_URL`: RabbitMQ connection string
- `SECRET_KEY`: JWT signing key (change in production!)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token lifetime

### Service URLs (Development)

- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Frontend**: http://localhost:8080 (via serve_frontend.py)
- **PostgreSQL**: localhost:5432 (user: haroon, password: haroon123)
- **Redis**: localhost:6379
- **RabbitMQ**: localhost:5672
- **RabbitMQ Management**: http://localhost:15672 (user: haroon, password: haroon123)

### CORS Configuration

Configured in `main.py` to allow all origins in development. Update for production:
```python
allow_origins=["*"]  # Change to specific domains in production
```

## Common Development Tasks

### Adding a New API Endpoint

1. Create Pydantic schema in `schemas/` for request/response validation
2. Add route handler in appropriate router file in `routers/`
3. Import and include router in `main.py` if new router file
4. Test via Swagger UI at http://localhost:8000/docs

### Adding a New Database Model

1. Define SQLAlchemy model in `models/`
2. Import in `database.py` or ensure it's imported somewhere
3. Run `python create_tables.py` to create tables
4. Create corresponding Pydantic schema in `schemas/`

### Implementing SSE Streaming

Example pattern (see `routers/orders.py:147-216`):
```python
@router.get("/{id}/stream")
async def stream_updates(id: int, token: str):
    # Verify token manually (SSE can't use Authorization header)
    # Return EventSourceResponse with async generator
    # Subscribe to Redis channel
    # Yield events in format: {"event": "type", "data": json_string}
```

### Working with Redis Pub/Sub

- **Publishing**: Use functions in `redis_client.py` (e.g., `publish_order_update()`)
- **Subscribing**: SSE endpoints subscribe to Redis channels and forward to clients
- **Channel naming**: `order:{order_id}`, `driver:order:{order_id}`, `restaurant:{restaurant_id}:notifications`

## Testing SSE Endpoints

SSE endpoints cannot be tested with standard HTTP clients. Use:

1. **Frontend JavaScript**:
```javascript
const eventSource = new EventSource(`/api/v1/orders/1/stream?token=${token}`);
eventSource.addEventListener('status', (e) => {
    const data = JSON.parse(e.data);
    console.log(data);
});
```

2. **curl** (will hang and stream events):
```bash
curl -N http://localhost:8000/api/v1/orders/1/stream?token=YOUR_TOKEN
```

## Database Connection Pattern

All route handlers use dependency injection for database sessions:
```python
def endpoint(db: Session = Depends(get_db)):
    # db session automatically managed (created, committed, closed)
```

## Security Notes

- Passwords hashed with bcrypt before storage
- Never store plaintext passwords
- JWT tokens are stateless (no session storage)
- Card numbers stored as last 4 digits only
- SQL injection prevented via SQLAlchemy ORM
- Input validation via Pydantic schemas

## Common Pitfalls

1. **SSE with Authorization headers**: EventSource API doesn't support custom headers. Pass token as query parameter.
2. **Redis connection pooling**: Use `get_redis()` function, don't create new connections directly.
3. **Database sessions**: Always use `Depends(get_db)`, never create manual sessions.
4. **Enum values**: When publishing to Redis, use `.value` on enums (e.g., `OrderStatus.PENDING.value`).
5. **Windows paths**: This project uses Windows paths. When running bash commands, use appropriate path separators.

## Debugging

### View Backend Logs
Backend logs appear in the terminal where `python main.py` is running.

### Check Redis Messages
```bash
docker exec -it haroon_redis redis-cli
SUBSCRIBE order:1  # Subscribe to order channel
PUBLISH order:1 "test message"  # Test publishing
```

### Query Database Directly
```bash
docker exec -it haroon_postgres psql -U haroon -d communication_patterns
SELECT * FROM orders WHERE id = 1;
```

### API Documentation
Interactive docs with request/response examples: http://localhost:8000/docs
