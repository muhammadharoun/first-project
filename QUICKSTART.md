# 🚀 Quick Start Guide

## Feature 1: Customer Account Management - Request-Response Pattern

### ✅ What's Already Done

All services are **already running**! Here's the current state:

**✅ Infrastructure (Running)**
- PostgreSQL (port 5432)
- Redis (port 6379)
- RabbitMQ (port 5672, Management: 15672)

**✅ Backend API (Running)**
- FastAPI server at http://localhost:8000
- Auto-reload enabled for development
- API docs at http://localhost:8000/docs

**✅ Database**
- All tables created
- Schema ready for all 4 features

**✅ Frontend**
- Complete UI with login/register
- Profile management
- Payment methods CRUD
- Located in `frontend/index.html`

---

## 🎯 How to Test Feature 1

### Method 1: Using the Frontend (Recommended)

1. **Start the frontend server**
   ```bash
   # Option 1: Use the automated launcher
   start.bat

   # Option 2: Start manually
   python serve_frontend.py
   ```

2. **Open in browser**
   - Visit http://localhost:8080
   - Frontend is now served on port 8080
   - Backend API is on port 8000

2. **Register a new account**
   - Click "Don't have an account? Register"
   - Fill in:
     - Email: test@example.com
     - Password: password123
     - Full Name: Test User
     - Phone: 1234567890
   - Click Register

3. **Explore the dashboard**
   - **Profile Tab**: View and update your information
   - **Payment Methods Tab**: Add/delete credit cards

4. **Test payment methods**
   - Add a card:
     - Card Number: 1234567890123456
     - Holder: Test User
     - Month: 12
     - Year: 2025
     - Type: Visa
   - Set as default
   - Delete and re-add

### Method 2: Using API Directly

**1. Register**
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@example.com\",\"password\":\"password123\",\"full_name\":\"Test User\",\"phone\":\"1234567890\"}"
```

**2. Login**
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"test@example.com\",\"password\":\"password123\"}"
```

**3. Get Profile** (use token from login)
```bash
curl -X GET http://localhost:8000/api/v1/account/profile \
  -H "Authorization: Bearer YOUR_TOKEN_HERE"
```

### Method 3: Using Swagger UI

1. Visit http://localhost:8000/docs
2. Click "Try it out" on any endpoint
3. Fill in the request body
4. Execute and see the response

---

## 📊 Testing Scenarios

### Scenario 1: New Customer Registration
1. Register with email: `customer1@test.com`
2. Verify instant response with JWT token
3. Check dashboard loads with user info

### Scenario 2: Profile Update
1. Login as existing user
2. Update full name to "Updated Name"
3. Verify immediate update on UI
4. Refresh page - changes persist

### Scenario 3: Payment Management
1. Add multiple payment methods
2. Set one as default
3. Verify default badge appears
4. Delete a non-default card
5. Try to add invalid card number (< 16 digits)

### Scenario 4: Authentication Flow
1. Logout
2. Try to access dashboard (should redirect to login)
3. Login with wrong password (should show error)
4. Login with correct credentials (should work)

---

## 🔍 Monitoring & Debugging

### Check API Health
```bash
curl http://localhost:8000/health
```

### View API Documentation
```
http://localhost:8000/docs
```

### Check Database
```bash
docker exec -it haroon_postgres psql -U haroon -d communication_patterns

# Inside PostgreSQL:
SELECT * FROM users;
SELECT * FROM payment_methods;
```

### View Logs
```bash
# Backend logs are shown in the running terminal
# Or check the background process output
```

### Access RabbitMQ Management
```
http://localhost:15672
Username: haroon
Password: haroon123
```

---

## 📝 Key Features to Test

### ✅ Request-Response Pattern Characteristics

**Test 1: Immediate Confirmation**
- Register/Login → Instant response
- Update profile → Immediate feedback
- Add payment → Synchronous confirmation

**Test 2: Strong Consistency**
- Update name → Refresh → Still updated
- Add card → Check list → Immediately visible
- Delete card → Reload → Still deleted

**Test 3: Error Handling**
- Duplicate email → Clear error message
- Wrong password → Proper error response
- Invalid card number → Validation error
- Missing required fields → Field-specific errors

**Test 4: Security**
- Logout → Can't access dashboard
- Invalid token → 401 Unauthorized
- Password → Stored as hash (check DB)

---

## 🛑 Troubleshooting

### Frontend not connecting to API?
- Verify backend is running: http://localhost:8000
- Check CORS is enabled
- Open browser console for errors

### Can't register/login?
- Check database: `docker exec -it haroon_postgres psql -U haroon -d communication_patterns`
- Verify tables exist: `\dt`
- Check API logs in terminal

### Payment methods not loading?
- Check authentication token in localStorage
- Verify JWT token hasn't expired
- Check browser console for API errors

---

## 📈 Performance Testing

Test the synchronous request-response pattern:

```bash
# Test login speed
time curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

Expected: < 100ms response time

---

## 🎯 Success Criteria

Feature 1 is working correctly if:

- ✅ Registration creates user instantly
- ✅ Login returns JWT token immediately
- ✅ Profile updates reflect in real-time
- ✅ Payment methods can be added/deleted
- ✅ Errors are handled gracefully
- ✅ UI is responsive and user-friendly
- ✅ Data persists after page refresh
- ✅ Security: Passwords hashed, JWT working

---

## 📞 Next Steps

After testing Feature 1, you can:

1. **Review the code** to understand the Request-Response pattern
2. **Check the README** for architecture details
3. **Prepare for Feature 2** (Order Tracking with SSE)
4. **Explore API docs** at http://localhost:8000/docs

---

**🎉 Enjoy testing Feature 1!**
