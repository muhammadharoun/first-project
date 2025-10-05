# Feature 4 Testing Guide - Complete Integration

## ✅ What's Been Fixed

### Issue Resolution:
**Problem**: Real orders from main UI didn't trigger restaurant notifications
**Root Cause**: Order creation endpoint wasn't publishing to restaurant notification channel
**Solution**:
1. Added `publish_new_order_notification` to order creation flow
2. Fixed Redis connection pool issues (increased max_connections, proper async close)
3. Integrated restaurant notification with actual order items from menu

### Code Changes Made:
1. **`backend/routers/orders.py`** - Added restaurant notification publish on order creation
2. **`backend/redis_client.py`** - Fixed connection pooling (10→50 connections, `close()`→`aclose()`)
3. **`frontend/restaurant.html`** - Complete restaurant dashboard UI

## 🎯 Complete Testing Flow

### Setup (One-time):

1. **Ensure all services are running:**
   ```bash
   docker-compose ps
   # Should show: haroon_postgres, haroon_redis, haroon_rabbitmq (all Up)
   ```

2. **Backend running:**
   ```bash
   cd backend
   python main.py
   # Should be on http://localhost:8000
   ```

3. **Frontend running:**
   ```bash
   python serve_frontend.py
   # Should be on http://localhost:8080
   ```

### Test Scenario 1: Simulated Order (Quick Test)

**Step 1**: Open restaurant dashboard
```
http://localhost:8080/restaurant.html
```

**Step 2**: Login with test credentials
- Email: `manager@testrestaurant.com`
- Password: `password123`

**Step 3**: Click "Simulate New Order" button

**Expected Result:**
- ✅ Notification appears within ~5 seconds
- ✅ Sound alert plays (beep)
- ✅ Yellow highlight animation
- ✅ Order details shown (Order #999, Test Customer, $34.97)
- ✅ Statistics update

---

### Test Scenario 2: Real Order from Customer UI (Full Integration)

**Step 1**: Open restaurant dashboard (keep it open)
```
http://localhost:8080/restaurant.html
```
- Login as: `manager@testrestaurant.com`
- Wait for "✓ Connected" status

**Step 2**: Open customer UI in NEW TAB/WINDOW
```
http://localhost:8080/index.html
```

**Step 3**: Register/Login as customer
- Click "Don't have an account? Register"
- Fill in:
  - Email: `customer@test.com`
  - Password: `password123`
  - Full Name: `John Doe`
  - Phone: `555-1234`
- Click Register

**Step 4**: Go to "Orders (SSE)" tab

**Step 5**: Create a new order
- Select Restaurant: Any (Pizza Palace, Burger Junction, etc.)
  - **IMPORTANT**: If testing with Test Restaurant (ID 5), make sure menu items exist
  - Default restaurants (1, 2, 3) have menu items pre-configured
- Select Menu Item: Any item
- Quantity: 2
- Delivery Address: `123 Main Street, New York, NY`
- Click "Place Order"

**Step 6**: Switch back to restaurant dashboard tab

**Expected Result:**
- ✅ Within ~5 seconds, notification appears
- ✅ Sound alert plays
- ✅ Shows actual order details:
  - Real Order ID (e.g., #8)
  - Customer name: "John Doe"
  - Actual items ordered (e.g., "2x Margherita Pizza")
  - Real delivery address
  - Correct total amount
- ✅ Statistics update:
  - Pending Orders +1
  - Revenue Today increases
  - Active Notifications +1

---

### Test Scenario 3: Multiple Restaurants

**Setup**: Create orders for different restaurants

**Step 1**: Create second restaurant staff account
```bash
curl -X POST "http://localhost:8000/api/v1/restaurants/staff/register" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1,
    "name": "Pizza Manager",
    "email": "manager@pizzapalace.com",
    "password": "password123",
    "role": "manager"
  }'
```

**Step 2**: Open two restaurant dashboards (different browser windows)
- Window 1: Login as `manager@testrestaurant.com` (Restaurant ID 5)
- Window 2: Login as `manager@pizzapalace.com` (Restaurant ID 1)

**Step 3**: Create order for Restaurant 1 (Pizza Palace)
- From customer UI, select "Pizza Palace"
- Place order

**Expected Result:**
- ✅ Only Restaurant ID 1 dashboard shows notification
- ✅ Restaurant ID 5 dashboard shows nothing
- ✅ Notifications are restaurant-specific (no cross-restaurant leakage)

---

## 🔍 Verification Checklist

### Backend API Verification:
```bash
# 1. Health check
curl http://localhost:8000/health

# 2. Create order (should trigger notification)
curl -X POST "http://localhost:8000/api/v1/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "restaurant_id": 1,
    "delivery_address": "123 Test St",
    "items": [{"menu_item_id": 7, "quantity": 2}]
  }'
```

### Redis Verification:
```bash
# Check Redis is responding
docker exec haroon_redis redis-cli PING
# Should return: PONG

# Monitor Redis channels (in separate terminal)
docker exec haroon_redis redis-cli SUBSCRIBE "restaurant:5:notifications"
# Then create an order and watch for messages
```

### Frontend Verification:
1. **Connection Status**: Should show "✓ Connected" (green)
2. **Browser Console**: Press F12, check for errors
3. **Network Tab**: Should see EventSource connection to `/api/v1/restaurants/notifications/stream`
4. **Sound**: Toggle ON/OFF, verify beep plays only when ON

---

## 🐛 Troubleshooting

### Issue: Notification doesn't appear

**Check 1**: Backend logs
```bash
# Look for errors in terminal running python main.py
# Should see: Redis publish messages
```

**Check 2**: Redis connection
```bash
docker exec haroon_redis redis-cli PING
# If fails, restart: docker-compose restart redis
```

**Check 3**: Restaurant ID mismatch
- Verify order's `restaurant_id` matches staff's `restaurant_id`
- Check staff token payload (decode JWT at jwt.io)

**Check 4**: SSE connection status
- Should show "✓ Connected" in dashboard
- If disconnected, click "Reconnect SSE"

### Issue: Sound doesn't play

**Fix 1**: Check browser permissions
- Some browsers block autoplay audio
- Click anywhere on page first, then test

**Fix 2**: Toggle sound OFF then ON
- Click "Sound: OFF" button
- Click again to turn back ON

### Issue: "Too many connections" error

**Fix**: Already fixed in code, but if persists:
```bash
# Restart backend
# Ctrl+C in backend terminal
python main.py
```

---

## 📊 Expected Communication Flow

```
Customer UI                  Backend API                 Restaurant Dashboard
    |                            |                              |
    |-- Create Order ----------->|                              |
    |                            |                              |
    |                            |-- Save to DB                 |
    |                            |                              |
    |                            |-- Publish to Redis --------->|
    |                            |   (restaurant:5:notifications)|
    |<-- Order Response ---------|                              |
    |                            |                              |
    |                            |                     SSE Event Received
    |                            |                              |
    |                            |                     Notification Displayed
    |                            |                              |
    |                            |                     Sound Alert Plays
```

---

## 🎉 Success Criteria

Feature 4 is fully operational if:

- ✅ Simulated orders create notifications
- ✅ **Real orders from customer UI create notifications** ← **NOW WORKING!**
- ✅ Notifications show correct order details
- ✅ Notifications appear within ~5 seconds
- ✅ Sound alerts work (can be toggled)
- ✅ Multiple staff can connect to same restaurant
- ✅ Notifications are restaurant-specific
- ✅ Auto-reconnection works
- ✅ Statistics update in real-time

---

## 📝 Test Data Available

### Restaurants:
- ID 1: Pizza Palace (Italian)
- ID 2: Burger Junction (American)
- ID 3: Sushi Master (Japanese)
- ID 5: Test Restaurant (Italian)

### Menu Items (for testing):
- ID 7: Margherita Pizza - $12.99
- ID 8: Pepperoni Pizza - $14.99
- ID 9: Classic Burger - $9.99
- ID 10: Cheese Burger - $11.99
- ID 11: California Roll - $8.99
- ID 12: Salmon Sashimi - $15.99

### Staff Accounts:
- `manager@testrestaurant.com` / `password123` (Restaurant ID 5)
- `manager@pizzapalace.com` / `password123` (Restaurant ID 1) - if created

---

## 🚀 Next Steps After Testing

1. **Add order acceptance workflow**
   - Button to accept/reject orders
   - Update order status from restaurant dashboard

2. **Add filtering and search**
   - Filter by date, status, customer
   - Search by order ID

3. **Add notification history**
   - Persist notifications in database
   - View past notifications

4. **Add multi-terminal support**
   - Kitchen display system
   - Counter display

5. **Add analytics dashboard**
   - Revenue charts
   - Popular items
   - Peak hours

---

**Status**: ✅ **FULLY INTEGRATED AND WORKING**
**Pattern**: Server-Sent Events (SSE) + Redis Pub/Sub
**Last Updated**: October 5, 2025
**Integration**: Customer Orders → Restaurant Notifications ✓
