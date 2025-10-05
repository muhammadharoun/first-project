# Feature 5: Chat Setup Guide - IMPORTANT

## ⚠️ Important Distinction:

### Chat UI (Feature 5) - Customer Support
- **URL**: http://localhost:8080/chat.html
- **Purpose**: Customer ↔ Support Agent chat
- **Login**: Use **CUSTOMER accounts** (NOT restaurant staff)

### Restaurant Dashboard (Feature 4) - Order Notifications
- **URL**: http://localhost:8080/restaurant.html
- **Purpose**: Restaurant order notifications
- **Login**: Use **RESTAURANT STAFF accounts**

---

## 🎯 How to Test Chat (Feature 5)

### Setup: You Need 2 Customer Accounts

**Account 1 (Customer):**
- Email: `testcustomer@example.com`
- Password: `password123`

**Account 2 (Agent/Support):**
- Email: `test@example.com`
- Password: `password123`

---

## 📝 Step-by-Step Test:

### Window 1: Customer
1. Open: **http://localhost:8080/chat.html**
2. Login as:
   - Email: `testcustomer@example.com`
   - Password: `password123`
3. Click "+ Start New Chat"
4. Send message: "I need help with my order"

### Window 2: Agent (Incognito/Private Window)
1. Open **Incognito/Private window**
2. Go to: **http://localhost:8080/chat.html**
3. Login as:
   - Email: `test@example.com`
   - Password: `password123`
4. You'll see customer's chat in "Your Chats" list
5. Click "Chat #1" to open it
6. Type response: "How can I help you?"
7. **Watch real-time chat work!** ✨

---

## 🔑 Working Customer Accounts for Chat:

### For Testing Chat:
✅ `testcustomer@example.com` / `password123`
✅ `test@example.com` / `password123`

### DON'T Use (These are for Restaurant Dashboard):
❌ `pizza@manager.com` - This is for restaurant dashboard, NOT chat
❌ `burger@manager.com` - This is for restaurant dashboard, NOT chat
❌ `manager@testrestaurant.com` - This is for restaurant dashboard, NOT chat

---

## 🏢 Restaurant Staff Accounts (Feature 4 Only):

**These work ONLY on:** http://localhost:8080/restaurant.html

- `pizza@manager.com` / `password123` ✅
- `burger@manager.com` / `password123` ✅
- `sushi@manager.com` / `password123` ✅
- `manager@testrestaurant.com` / `password123` ✅

---

## 📱 Quick Reference:

### For Customer Support Chat (Feature 5):
```
URL: http://localhost:8080/chat.html
Account Type: CUSTOMER accounts
Test Accounts:
  - testcustomer@example.com / password123
  - test@example.com / password123
```

### For Restaurant Notifications (Feature 4):
```
URL: http://localhost:8080/restaurant.html
Account Type: RESTAURANT STAFF accounts
Test Accounts:
  - pizza@manager.com / password123
  - burger@manager.com / password123
```

---

## 🆘 If You Still Can't Login to Chat:

### Option 1: Create New Customer Account
1. Go to: http://localhost:8080/index.html
2. Click "Don't have an account? Register"
3. Register as:
   - Email: `agent@support.com`
   - Password: `password123`
   - Name: Support Agent
4. Then use this on chat.html

### Option 2: Verify Account Exists
```bash
# Check customer accounts
docker exec haroon_postgres psql -U haroon -d communication_patterns \
  -c "SELECT id, email, full_name FROM users;"
```

---

## ✅ Correct Test Flow:

### ❌ WRONG:
- Window 1: Login to **chat.html** with `testcustomer@example.com`
- Window 2: Login to **chat.html** with `pizza@manager.com` ← **WON'T WORK!**

### ✅ CORRECT:
- Window 1: Login to **chat.html** with `testcustomer@example.com`
- Window 2: Login to **chat.html** with `test@example.com` ← **WORKS!**

---

## 🎯 Summary:

**Feature 5 (Chat)** = Customer accounts ONLY
- testcustomer@example.com ✅
- test@example.com ✅

**Feature 4 (Restaurant)** = Restaurant staff accounts ONLY
- pizza@manager.com ✅
- burger@manager.com ✅

**They are separate systems with separate login databases!**

---

## 🚀 Ready to Test?

1. **Window 1**: http://localhost:8080/chat.html
   - Login: `testcustomer@example.com` / `password123`
   - Start new chat

2. **Window 2 (Incognito)**: http://localhost:8080/chat.html
   - Login: `test@example.com` / `password123`
   - Open Chat #1
   - Chat in real-time! 🎉

---

**Last Updated**: October 5, 2025
