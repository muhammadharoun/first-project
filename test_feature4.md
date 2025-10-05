# Testing Feature 4: Restaurant Notifications

## ✅ Setup Complete

### What's Been Done:
1. **Fixed Redis client** - Added missing datetime and json imports
2. **Verified API endpoints** - All restaurant notification endpoints working
3. **Created Restaurant Dashboard UI** - New `frontend/restaurant.html` with:
   - Staff authentication (login form)
   - Real-time SSE notifications
   - Live statistics dashboard
   - Pending orders display
   - Sound alerts for new orders
   - Test controls for simulating orders

### Test Data Created:
- **Restaurant**: Test Restaurant (ID: 5)
- **Staff Account**:
  - Email: manager@testrestaurant.com
  - Password: password123
  - Role: manager

## 🧪 How to Test Feature 4

### Step 1: Start the Frontend Server

Open a terminal and run:
```bash
cd "C:\Users\Mohammed haroon\Desktop\projects\Backend Course\project1-new"
python serve_frontend.py
```

The frontend will be available at: http://localhost:8080

### Step 2: Open Restaurant Dashboard

Open your browser and navigate to:
```
http://localhost:8080/restaurant.html
```

### Step 3: Login to Restaurant Dashboard

Use the pre-filled credentials:
- **Email**: manager@testrestaurant.com
- **Password**: password123

Click "Login to Dashboard"

### Step 4: Test Real-time Notifications

Once logged in, you'll see:
- ✅ Connection status (should show "✓ Connected")
- ✅ Statistics dashboard (Orders Today, Revenue, Pending Orders)
- ✅ Empty notification feed waiting for orders

**To test notifications:**

#### Method 1: Use the UI Button
1. Click the "Simulate New Order" button in the Testing Controls section
2. Within ~5 seconds, you should see:
   - A new notification appear with animation
   - Sound alert (beep)
   - Updated statistics
   - Notification highlighted in yellow (new order)

#### Method 2: Use API Directly
Open another terminal and run:
```bash
curl -X POST "http://localhost:8000/api/v1/restaurants/simulate-order/5"
```

You should see the notification appear in the dashboard within 5 seconds.

### Step 5: Test Features

**Test the following features:**

1. **Multiple Notifications**
   - Click "Simulate New Order" multiple times
   - Each order should appear in the notification feed
   - Counter should increment

2. **Sound Alerts**
   - Toggle "Sound: ON" to "Sound: OFF"
   - Simulate an order
   - No sound should play
   - Toggle back to ON and test again

3. **Connection Status**
   - The status indicator should show "✓ Connected" (green)
   - If you restart the backend, it should show "✗ Disconnected" (red)
   - After backend restarts, it auto-reconnects in 5 seconds

4. **Clear Notifications**
   - Click "Clear Notifications" button
   - All notifications should be removed
   - Counter resets to 0

5. **Reconnect SSE**
   - Click "Reconnect SSE" to manually reconnect the stream
   - Should show "Connecting..." then "✓ Connected"

## 📊 What You Should See

### Notification Details Include:
- 🔔 New Order indicator
- Order ID
- Customer name
- Total amount
- Delivery address
- List of items ordered
- Timestamp

### Statistics Updated:
- Orders Today: Increments with each order
- Revenue Today: Total $ from all orders
- Pending Orders: Count of orders in pending status
- Active Notifications: Count in notification feed

## 🎯 Communication Pattern: SSE (Server-Sent Events)

### How It Works:
1. **Restaurant staff logs in** → JWT token generated
2. **SSE connection opened** → `/api/v1/restaurants/notifications/stream?token=...`
3. **Server pushes events** → When new order created
4. **Redis Pub/Sub** → Broadcasts to all connected staff terminals
5. **Real-time updates** → Notifications appear within ~5 seconds

### Architecture:
```
New Order → Redis Pub/Sub → SSE Stream → Restaurant Dashboard
              ↓
        (restaurant:5:notifications channel)
```

## 🔧 Troubleshooting

### If notifications don't appear:
1. Check backend is running: `curl http://localhost:8000/health`
2. Check Redis is running: `docker exec haroon_redis redis-cli PING`
3. Check browser console for errors (F12 → Console tab)
4. Verify connection status shows "✓ Connected"

### If login fails:
1. Verify staff account exists:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/restaurants/staff/login" \
     -H "Content-Type: application/json" \
     -d '{"email":"manager@testrestaurant.com","password":"password123"}'
   ```

### If SSE disconnects:
- Auto-reconnection happens after 5 seconds
- Click "Reconnect SSE" to manually reconnect
- Check backend logs for errors

## 🎉 Success Criteria

Feature 4 is working correctly if:

- ✅ Staff can login to restaurant dashboard
- ✅ SSE connection establishes successfully
- ✅ Simulated orders appear as notifications
- ✅ Notifications display within ~5 seconds
- ✅ Sound alerts play for new orders
- ✅ Statistics update in real-time
- ✅ Multiple staff can connect simultaneously
- ✅ Auto-reconnection works after network issues
- ✅ UI is responsive and animations work

## 📝 API Endpoints Available

- `POST /api/v1/restaurants/register` - Register new restaurant
- `POST /api/v1/restaurants/staff/register` - Register staff member
- `POST /api/v1/restaurants/staff/login` - Staff authentication
- `GET /api/v1/restaurants/notifications/stream` - SSE stream (requires token)
- `GET /api/v1/restaurants/notifications/poll` - Long polling fallback
- `GET /api/v1/restaurants/dashboard` - Get dashboard data
- `POST /api/v1/restaurants/simulate-order/{restaurant_id}` - Simulate order (testing)

## 🚀 Next Steps

After successful testing:
1. Create real orders from customer UI (Feature 2)
2. Connect real order creation to restaurant notifications
3. Add order acceptance/rejection workflow
4. Implement order status updates
5. Add filtering and search in notifications

---

**Feature 4 Status**: ✅ **READY FOR TESTING**
**Pattern**: Server-Sent Events (SSE) with Redis Pub/Sub
**Last Updated**: October 5, 2025
