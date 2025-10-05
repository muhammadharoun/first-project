# Login Credentials Reference

## 🔐 Test Accounts

### Customer Accounts:

**Account 1: Test Customer**
- Email: `testcustomer@example.com`
- Password: `password123`
- Use for: Chat testing, orders

**Account 2: Admin**
- Email: `admin@admin.com`
- Password: *(varies - register if needed)*
- Use for: General testing

**Account 3: Test Account**
- Email: `test@example.com`
- Password: `password123`
- Use for: General testing

---

### Restaurant Staff Accounts:

**Pizza Palace (Restaurant 1)**
- Email: `pizza@manager.com`
- Password: `password123`
- Dashboard: http://localhost:8080/restaurant.html

**Burger Junction (Restaurant 2)**
- Email: `burger@manager.com`
- Password: `password123`
- Dashboard: http://localhost:8080/restaurant.html

**Sushi Master (Restaurant 3)**
- Email: `sushi@manager.com`
- Password: `password123`
- Dashboard: http://localhost:8080/restaurant.html

**Test Restaurant (Restaurant 5)**
- Email: `manager@testrestaurant.com`
- Password: `password123`
- Dashboard: http://localhost:8080/restaurant.html

---

## 📱 Application URLs

### Customer Apps:
- **Main App**: http://localhost:8080/index.html
- **Chat App**: http://localhost:8080/chat.html

### Restaurant Apps:
- **Restaurant Dashboard**: http://localhost:8080/restaurant.html

### API:
- **API Base**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🧪 Quick Test Logins

### For Chat Testing (Feature 5):

**Customer Window:**
```
URL: http://localhost:8080/chat.html
Email: testcustomer@example.com
Password: password123
```

**Agent Window (Incognito/Private):**
```
1. Register new user at: http://localhost:8080/index.html
   Email: agent@test.com
   Password: password123
   Name: Support Agent

2. Open chat: http://localhost:8080/chat.html
   Email: agent@test.com
   Password: password123
```

---

### For Restaurant Notifications (Feature 4):

**Restaurant Dashboard:**
```
URL: http://localhost:8080/restaurant.html
Click: "🍕 Pizza Palace" button
(Auto-fills: pizza@manager.com / password123)
```

**Customer (Place Order):**
```
URL: http://localhost:8080/index.html
Email: testcustomer@example.com
Password: password123

Go to: Orders (SSE) tab
Select: Pizza Palace
Place order → Appears in restaurant dashboard!
```

---

## 🔄 If Login Fails:

### Option 1: Use Existing Account
Try these working accounts:
- `testcustomer@example.com` / `password123`
- `test@example.com` / `password123`

### Option 2: Register New Account
1. Go to: http://localhost:8080/index.html
2. Click "Don't have an account? Register"
3. Fill in details with your own email
4. Use that email/password for login

### Option 3: Reset (if needed)
Check what users exist:
```bash
docker exec haroon_postgres psql -U haroon -d communication_patterns \
  -c "SELECT id, email FROM users;"
```

---

## 📊 Feature-Specific Logins

### Feature 1: Account Management
- Any registered user
- Test with: `testcustomer@example.com` / `password123`

### Feature 2: Order Tracking (SSE)
- Any customer account
- Test with: `testcustomer@example.com` / `password123`

### Feature 3: Driver Tracking
- Driver accounts needed (use API to create)

### Feature 4: Restaurant Notifications
- **Restaurant**: `pizza@manager.com` / `password123`
- **Customer**: `testcustomer@example.com` / `password123`

### Feature 5: WebSocket Chat
- **Customer**: `testcustomer@example.com` / `password123`
- **Agent**: Create new user or use `test@example.com` / `password123`

---

## ✅ Verified Working Credentials

Last verified: October 5, 2025

✅ testcustomer@example.com / password123
✅ test@example.com / password123
✅ pizza@manager.com / password123
✅ burger@manager.com / password123
✅ sushi@manager.com / password123
✅ manager@testrestaurant.com / password123

---

## 🆘 Still Can't Login?

1. **Register a fresh account:**
   - http://localhost:8080/index.html
   - Click "Register"
   - Use any email@example.com / password123

2. **Check backend is running:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Check database:**
   ```bash
   docker exec haroon_postgres psql -U haroon -d communication_patterns \
     -c "SELECT email FROM users;"
   ```
