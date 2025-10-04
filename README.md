# Haroon Communication Patterns - Food Delivery System

A comprehensive food delivery application showcasing different communication patterns in modern web development.

## 🎯 Project Overview

This project implements a complete food delivery system with multiple communication patterns:
- **Feature 1**: Customer Account Management (Request-Response) ✅
- **Feature 2**: Order Tracking (Event-Driven/SSE) ✅
- **Feature 3**: Driver Location Tracking (SSE) ✅
- **Feature 4**: Restaurant Notifications (RabbitMQ) - Coming Soon

## 🏗️ Architecture

### Technology Stack
- **Backend**: FastAPI (Python)
- **Database**: PostgreSQL
- **Cache**: Redis
- **Message Queue**: RabbitMQ
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Containerization**: Docker & Docker Compose

### Database Schema
```
users ──┬── orders ─── order_items ─── menu_items ─── restaurants
        │
        └── payment_methods

drivers ─── driver_locations
    └──── orders
```

## 🚀 Getting Started

### Prerequisites
- Docker & Docker Compose
- Python 3.11+
- Modern web browser

### Installation

1. **Clone and navigate to project**
```bash
cd "C:\Users\Mohammed haroon\Desktop\projects\Backend Course\project1-new"
```

2. **Install Python dependencies**
```bash
pip install -r requirements.txt
```

3. **Start infrastructure services**
```bash
docker-compose up -d
```

4. **Verify services are running**
```bash
docker-compose ps
```

### Running the Application

1. **Start the backend server**
```bash
cd backend
python main.py
```
The API will be available at: http://localhost:8000

2. **Open the frontend**
- Open `frontend/index.html` in your browser
- Or use Live Server (VSCode extension)

### API Documentation
Visit http://localhost:8000/docs for interactive Swagger documentation

## ✅ Feature 1: Customer Account Management

### Implementation Details
**Pattern**: Request-Response (Synchronous)

**Why This Pattern?**
- Immediate confirmation for authentication
- Secure handling of sensitive data (passwords, payment info)
- Low latency for critical operations
- Strong consistency guarantees

### API Endpoints

#### Authentication
- `POST /api/v1/auth/register` - Register new customer
- `POST /api/v1/auth/login` - Login customer

#### Account Management
- `GET /api/v1/account/profile` - Get user profile
- `PUT /api/v1/account/profile` - Update user profile
- `POST /api/v1/account/payment-methods` - Add payment method
- `GET /api/v1/account/payment-methods` - List payment methods
- `DELETE /api/v1/account/payment-methods/{id}` - Remove payment method

### Features
✅ JWT-based authentication
✅ Password hashing with bcrypt
✅ Profile management (name, phone)
✅ Payment methods CRUD
✅ Responsive UI with error handling
✅ Session persistence (localStorage)

### Testing the Application

1. **Register a new account**
   - Click "Don't have an account? Register"
   - Fill in: email, password, full name, phone
   - Submit to create account

2. **Login**
   - Use registered email and password
   - Automatic redirect to dashboard

3. **Update Profile**
   - Navigate to Profile tab
   - Update name or phone number
   - See instant confirmation

4. **Manage Payment Methods**
   - Navigate to Payment Methods tab
   - Add a card (16-digit number, expiry, holder name)
   - Set default payment method
   - Delete unwanted cards

## 📁 Project Structure

```
project1-new/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration
│   ├── database.py          # Database connection
│   ├── auth.py              # JWT authentication
│   ├── models/              # SQLAlchemy models
│   │   ├── user.py
│   │   ├── order.py
│   │   ├── driver.py
│   │   └── restaurant.py
│   ├── schemas/             # Pydantic schemas
│   │   └── user.py
│   └── routers/             # API endpoints
│       ├── auth.py
│       └── account.py
├── frontend/
│   ├── index.html           # Main UI
│   ├── css/
│   │   └── styles.css       # Styling
│   └── js/
│       └── app.js           # Frontend logic
├── docker-compose.yml       # Services orchestration
├── requirements.txt         # Python dependencies
└── README.md

```

## 🔌 Services Access

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432 (user: haroon, password: haroon123)
- **Redis**: localhost:6379
- **RabbitMQ**: localhost:5672
- **RabbitMQ Management**: http://localhost:15672 (user: haroon, password: haroon123)

## 🛠️ Development

### Database Management
```bash
# Access PostgreSQL
docker exec -it haroon_postgres psql -U haroon -d communication_patterns

# List tables
\dt

# View table structure
\d users
```

### Backend Development
```bash
cd backend
uvicorn main:app --reload  # Auto-reload on changes
```

## 🔐 Security Features

- Password hashing using bcrypt
- JWT token-based authentication
- Token expiration (24 hours)
- CORS protection
- SQL injection prevention (SQLAlchemy ORM)
- Input validation (Pydantic)

## 📊 Communication Pattern Analysis

### Feature 1: Request-Response
**Characteristics:**
- ✅ Synchronous communication
- ✅ Immediate response
- ✅ Strong consistency
- ✅ Simple error handling
- ✅ Easy to debug

**Trade-offs:**
- ⚠️ Client waits for response
- ⚠️ No offline support
- ⚠️ Tight coupling

**Best For:**
- Authentication
- Critical data operations
- Payment processing
- Profile management

## 🚦 Next Features (Coming Soon)

### Feature 2: Order Tracking (SSE)
- Real-time order status updates
- Server-Sent Events for push notifications
- Unidirectional event stream

### Feature 3: Driver Location Tracking (SSE) ✅
- Real-time driver location streaming via Server-Sent Events
- Smooth location interpolation and animations
- Interactive mini-map with live updates
- Auto-reconnection for network resilience
- Driver simulation for testing

### Feature 4: Restaurant Notifications (RabbitMQ)
- Asynchronous message processing
- Reliable event delivery
- Decoupled architecture

## 📝 License

This project is for educational purposes.

## 👤 Author

**Haroon**

---

**Built with ❤️ demonstrating modern communication patterns**
