# 🏛️ System Architecture

## Feature 1: Customer Account Management (Request-Response Pattern)

### 📊 Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Browser)                       │
│  ┌────────────┐  ┌──────────────┐  ┌──────────────────────┐    │
│  │   Login/   │  │   Profile    │  │  Payment Methods     │    │
│  │  Register  │  │  Dashboard   │  │     Management       │    │
│  └────────────┘  └──────────────┘  └──────────────────────┘    │
│         │                │                      │                │
│         └────────────────┴──────────────────────┘                │
│                          │                                        │
│                    [localStorage]                                │
│                   (JWT Token, User)                              │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/HTTPS
                              │ JSON
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FASTAPI BACKEND                              │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                   API Routes                            │    │
│  │  ┌──────────────┐          ┌────────────────────┐      │    │
│  │  │    /auth     │          │     /account       │      │    │
│  │  │  - register  │          │    - profile       │      │    │
│  │  │  - login     │          │    - payment-      │      │    │
│  │  │              │          │      methods       │      │    │
│  │  └──────────────┘          └────────────────────┘      │    │
│  └────────────────────────────────────────────────────────┘    │
│                          │                                        │
│  ┌────────────────────────────────────────────────────────┐    │
│  │              Middleware & Security                      │    │
│  │  - CORS                                                 │    │
│  │  - JWT Verification                                     │    │
│  │  - Request Validation (Pydantic)                       │    │
│  └────────────────────────────────────────────────────────┘    │
│                          │                                        │
│  ┌────────────────────────────────────────────────────────┐    │
│  │                Business Logic                           │    │
│  │  - Password Hashing (bcrypt)                           │    │
│  │  - JWT Token Generation                                 │    │
│  │  - User Authentication                                  │    │
│  │  - Profile Management                                   │    │
│  │  - Payment CRUD Operations                             │    │
│  └────────────────────────────────────────────────────────┘    │
│                          │                                        │
│  ┌────────────────────────────────────────────────────────┐    │
│  │              Data Access Layer (ORM)                    │    │
│  │  - SQLAlchemy Models                                    │    │
│  │  - Session Management                                   │    │
│  │  - Query Optimization                                   │    │
│  └────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ SQL Queries
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     POSTGRESQL DATABASE                          │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────┐    │
│  │    users     │  │ payment_methods  │  │    orders      │    │
│  │              │  │                  │  │                │    │
│  │ - id         │  │ - id             │  │ - id           │    │
│  │ - email      │  │ - user_id (FK)   │  │ - user_id (FK) │    │
│  │ - password   │  │ - card_last4     │  │ - total_amount │    │
│  │ - full_name  │  │ - card_type      │  │ - status       │    │
│  │ - phone      │  │ - is_default     │  │ ...            │    │
│  └──────────────┘  └──────────────────┘  └────────────────┘    │
│                                                                   │
│  ┌──────────────┐  ┌──────────────────┐  ┌────────────────┐    │
│  │  restaurants │  │   menu_items     │  │    drivers     │    │
│  │              │  │                  │  │                │    │
│  │ (Feature 2+) │  │  (Feature 2+)    │  │  (Feature 3)   │    │
│  └──────────────┘  └──────────────────┘  └────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request-Response Flow

### User Registration Flow

```
┌─────────┐                    ┌─────────┐                    ┌──────────┐
│ Browser │                    │ FastAPI │                    │ Database │
└────┬────┘                    └────┬────┘                    └────┬─────┘
     │                              │                              │
     │  POST /auth/register         │                              │
     │  {email, password, ...}      │                              │
     │─────────────────────────────>│                              │
     │                              │                              │
     │                              │  Validate Input             │
     │                              │  (Pydantic)                 │
     │                              │                              │
     │                              │  Check Email Exists          │
     │                              │─────────────────────────────>│
     │                              │                              │
     │                              │<─────────────────────────────│
     │                              │  (Email not found)           │
     │                              │                              │
     │                              │  Hash Password              │
     │                              │  (bcrypt)                    │
     │                              │                              │
     │                              │  INSERT user                 │
     │                              │─────────────────────────────>│
     │                              │                              │
     │                              │<─────────────────────────────│
     │                              │  (User created, ID=1)        │
     │                              │                              │
     │                              │  Generate JWT Token         │
     │                              │  {sub: 1, exp: ...}          │
     │                              │                              │
     │  200 OK                      │                              │
     │  {token, user}              │                              │
     │<─────────────────────────────│                              │
     │                              │                              │
     │  Store token in localStorage │                              │
     │                              │                              │
```

### Profile Update Flow

```
┌─────────┐                    ┌─────────┐                    ┌──────────┐
│ Browser │                    │ FastAPI │                    │ Database │
└────┬────┘                    └────┬────┘                    └────┬─────┘
     │                              │                              │
     │  PUT /account/profile        │                              │
     │  Authorization: Bearer JWT   │                              │
     │  {full_name, phone}         │                              │
     │─────────────────────────────>│                              │
     │                              │                              │
     │                              │  Verify JWT Token           │
     │                              │                              │
     │                              │  Extract user_id from token │
     │                              │                              │
     │                              │  SELECT user WHERE id=1      │
     │                              │─────────────────────────────>│
     │                              │                              │
     │                              │<─────────────────────────────│
     │                              │  (User found)                │
     │                              │                              │
     │                              │  UPDATE user                 │
     │                              │  SET full_name=..., phone=.. │
     │                              │─────────────────────────────>│
     │                              │                              │
     │                              │<─────────────────────────────│
     │                              │  (Update successful)         │
     │                              │                              │
     │  200 OK                      │                              │
     │  {updated_user}             │                              │
     │<─────────────────────────────│                              │
     │                              │                              │
     │  Update UI immediately      │                              │
     │                              │                              │
```

---

## 🔐 Security Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Security Layers                       │
│                                                          │
│  Layer 1: Transport Security                            │
│  ┌────────────────────────────────────────────────┐    │
│  │  HTTPS (Production)                             │    │
│  │  CORS Protection                                │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  Layer 2: Authentication                                │
│  ┌────────────────────────────────────────────────┐    │
│  │  JWT Token Verification                         │    │
│  │  Token Expiration (24h)                        │    │
│  │  Bearer Token in Headers                        │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  Layer 3: Input Validation                              │
│  ┌────────────────────────────────────────────────┐    │
│  │  Pydantic Schema Validation                     │    │
│  │  Type Checking                                  │    │
│  │  Field Constraints (min, max, pattern)        │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  Layer 4: Data Protection                               │
│  ┌────────────────────────────────────────────────┐    │
│  │  Password Hashing (bcrypt)                      │    │
│  │  No Plaintext Passwords                         │    │
│  │  Card Number Masking (last 4 digits)          │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  Layer 5: Database Security                             │
│  ┌────────────────────────────────────────────────┐    │
│  │  ORM (SQL Injection Prevention)                │    │
│  │  Parameterized Queries                          │    │
│  │  Foreign Key Constraints                        │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 Database Schema (Entity Relationship)

```
┌─────────────────┐
│     users       │
├─────────────────┤
│ PK id           │
│    email        │◄────┐
│    password_hash│     │
│    full_name    │     │
│    phone        │     │
│    created_at   │     │
└─────────────────┘     │
         │              │
         │              │
         │ 1            │
         │              │
         │              │
         │ N            │ N
         ▼              │
┌─────────────────┐     │
│ payment_methods │     │
├─────────────────┤     │
│ PK id           │     │
│ FK user_id      │─────┘
│    card_last4   │
│    card_type    │
│    card_holder  │
│    expiry_month │
│    expiry_year  │
│    is_default   │
└─────────────────┘

(For Features 2-4: orders, restaurants, drivers, etc.)
```

---

## 🔄 Communication Pattern: Request-Response

### Characteristics

**Synchronous Communication**
- Client sends request
- Client waits for response
- Server processes immediately
- Response sent back to client
- Client receives result

```
Client ──[Request]──> Server ──[Process]──> Database
                                    │
Client <──[Response]── Server <────┘
```

### Advantages in Feature 1

1. **Immediate Feedback**
   - Login/Register: Instant confirmation
   - Profile update: Real-time reflection
   - Payment CRUD: Immediate result

2. **Strong Consistency**
   - Data always up-to-date
   - No stale reads
   - Guaranteed state sync

3. **Simple Error Handling**
   - Errors returned immediately
   - Clear failure points
   - Easy debugging

4. **Predictable Behavior**
   - Request → Response flow
   - Known latency
   - Deterministic outcomes

### Trade-offs

**Pros:**
- ✅ Simple to implement
- ✅ Easy to debug
- ✅ Strong consistency
- ✅ Immediate feedback

**Cons:**
- ⚠️ Client blocks on request
- ⚠️ No offline support
- ⚠️ Scalability challenges at high load
- ⚠️ Tight coupling

---

## 🛠️ Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend Layer                        │
│  ┌────────────────────────────────────────────────┐    │
│  │  HTML5 + CSS3 + Vanilla JavaScript             │    │
│  │  - Modern ES6+ features                         │    │
│  │  - Fetch API for HTTP requests                 │    │
│  │  - LocalStorage for persistence                │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                          │
                          │ HTTP/JSON
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Backend Layer                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  FastAPI (Python 3.11+)                        │    │
│  │  - Async/Await support                         │    │
│  │  - Automatic API documentation                 │    │
│  │  - Type hints & validation                     │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Key Libraries                                  │    │
│  │  - Pydantic: Data validation                   │    │
│  │  - SQLAlchemy: ORM                             │    │
│  │  - python-jose: JWT handling                   │    │
│  │  - passlib: Password hashing                   │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                          │
                          │ SQL
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Database Layer                         │
│  ┌────────────────────────────────────────────────┐    │
│  │  PostgreSQL 15                                  │    │
│  │  - ACID compliance                              │    │
│  │  - Relational data model                       │    │
│  │  - Foreign key constraints                     │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│              Infrastructure (For Future Features)        │
│  ┌────────────────┐  ┌─────────────────────────────┐   │
│  │  Redis         │  │  RabbitMQ                    │   │
│  │  (Caching/     │  │  (Message Queue              │   │
│  │   Pub-Sub)     │  │   for Feature 4)             │   │
│  └────────────────┘  └─────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## 📈 Scalability Considerations

### Current Architecture (Feature 1)

**Vertical Scaling**
- Increase server resources
- More CPU/RAM for FastAPI
- Larger database instance

**Horizontal Scaling Potential**
- Multiple FastAPI instances
- Load balancer in front
- Database read replicas
- Redis for session caching

```
                    ┌─────────────┐
                    │ Load        │
                    │ Balancer    │
                    └──────┬──────┘
                           │
          ┌────────────────┼────────────────┐
          │                │                │
          ▼                ▼                ▼
    ┌─────────┐      ┌─────────┐      ┌─────────┐
    │ FastAPI │      │ FastAPI │      │ FastAPI │
    │ Instance│      │ Instance│      │ Instance│
    └────┬────┘      └────┬────┘      └────┬────┘
         │                │                │
         └────────────────┼────────────────┘
                          │
                          ▼
                  ┌───────────────┐
                  │  PostgreSQL   │
                  │  (with read   │
                  │   replicas)   │
                  └───────────────┘
```

---

## 🚀 Deployment Architecture (Production Ready)

```
┌─────────────────────────────────────────────────────────┐
│                      Production                          │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │  Frontend: Static hosting (Netlify/Vercel)    │    │
│  └────────────────────────────────────────────────┘    │
│                          │                              │
│                          │ HTTPS                        │
│                          ▼                              │
│  ┌────────────────────────────────────────────────┐    │
│  │  API Gateway / CDN                              │    │
│  └────────────────────────────────────────────────┘    │
│                          │                              │
│                          ▼                              │
│  ┌────────────────────────────────────────────────┐    │
│  │  FastAPI (Container)                            │    │
│  │  - Docker image                                 │    │
│  │  - Environment variables                        │    │
│  │  - Health checks                                │    │
│  └────────────────────────────────────────────────┘    │
│                          │                              │
│                          ▼                              │
│  ┌────────────────────────────────────────────────┐    │
│  │  Managed PostgreSQL (AWS RDS/Heroku)           │    │
│  │  - Automated backups                            │    │
│  │  - Multi-AZ deployment                          │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

---

## 📝 API Design Principles

### RESTful Design
- **Resources**: users, payment-methods
- **HTTP Methods**: GET, POST, PUT, DELETE
- **Status Codes**: 200, 201, 204, 400, 401, 404
- **JSON**: Request/Response format

### Versioning
- Prefix: `/api/v1/`
- Future-proof for API changes

### Authentication
- Bearer token in header
- `Authorization: Bearer <JWT>`

### Response Format
```json
{
  "data": {...},
  "message": "Success",
  "status": 200
}
```

---

**Last Updated**: October 4, 2025
**Architecture Version**: 1.0
