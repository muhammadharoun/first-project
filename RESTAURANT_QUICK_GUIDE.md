# Restaurant Notifications - Quick Setup Guide

## ✅ Problem Solved!

**Issue**: You were logged into **Test Restaurant (ID 5)** but creating orders for **Pizza Palace, Burger Junction, Sushi Master (IDs 1, 2, 3)**.

**Solution**: Created staff accounts for all restaurants with quick login buttons!

---

## 🚀 Quick Test (2 Minutes)

### Step 1: Open Restaurant Dashboard
```
http://localhost:8080/restaurant.html
```

### Step 2: Click Quick Login Button
Choose the restaurant you want to monitor:

- 🍕 **Pizza Palace** - Click "Pizza Palace" button
- 🍔 **Burger Junction** - Click "Burger Junction" button
- 🍣 **Sushi Master** - Click "Sushi Master" button
- 🍽️ **Test Restaurant** - Click "Test Restaurant" button

**All passwords are:** `password123`

### Step 3: Wait for Connection
- Status should change to "✓ Connected" (green)
- Dashboard shows restaurant name

### Step 4: Create an Order
**Open customer UI in NEW TAB:**
```
http://localhost:8080/index.html
```

1. Login as: `admin@admin.com` (or any customer)
2. Go to "Orders (SSE)" tab
3. **Select the SAME restaurant** you're monitoring:
   - If monitoring Pizza Palace → Select "Pizza Palace" in dropdown
   - If monitoring Burger Junction → Select "Burger Junction"
   - If monitoring Sushi Master → Select "Sushi Master"
4. Select any menu item
5. Enter quantity and address
6. Click "Place Order"

### Step 5: Check Restaurant Dashboard
- Switch back to restaurant dashboard tab
- Within ~5 seconds: **Notification appears!** 🔔
- Sound alert plays
- Shows: Order ID, Customer name, Items, Address

---

## 📋 Restaurant & Staff Mapping

| Restaurant ID | Name | Staff Email | Password |
|--------------|------|-------------|----------|
| 1 | Pizza Palace | pizza@manager.com | password123 |
| 2 | Burger Junction | burger@manager.com | password123 |
| 3 | Sushi Master | sushi@manager.com | password123 |
| 5 | Test Restaurant | manager@testrestaurant.com | password123 |

---

## 🎯 Testing Multiple Restaurants

**Scenario**: Test that notifications are restaurant-specific

1. **Open 3 browser windows/tabs** for restaurant dashboard
2. **Login to different restaurants:**
   - Window 1: Login as Pizza Palace
   - Window 2: Login as Burger Junction
   - Window 3: Login as Sushi Master

3. **Create order for Pizza Palace** from customer UI
   - Select "Pizza Palace" in dropdown
   - Place order

4. **Verify:**
   - ✅ Only Pizza Palace dashboard shows notification
   - ❌ Burger Junction shows nothing
   - ❌ Sushi Master shows nothing

5. **Create order for Burger Junction**
   - Select "Burger Junction" in dropdown
   - Place order

6. **Verify:**
   - ✅ Only Burger Junction dashboard shows notification
   - ❌ Other restaurants show nothing

---

## 🔍 Restaurant Menu Items

Each restaurant has specific menu items:

### Pizza Palace (Restaurant 1)
- Menu Item 7: Margherita Pizza - $12.99
- Menu Item 8: Pepperoni Pizza - $14.99

### Burger Junction (Restaurant 2)
- Menu Item 9: Classic Burger - $9.99
- Menu Item 10: Cheese Burger - $11.99

### Sushi Master (Restaurant 3)
- Menu Item 11: California Roll - $8.99
- Menu Item 12: Salmon Sashimi - $15.99

---

## 🐛 Troubleshooting

### "I'm not seeing notifications!"

**Check 1**: Are you monitoring the SAME restaurant as the order?
- Dashboard restaurant must match order restaurant
- Example: If logged into Pizza Palace, create order for Pizza Palace

**Check 2**: Connection status
- Should show "✓ Connected" (green)
- If disconnected, click "Reconnect SSE"

**Check 3**: Restaurant ID mismatch
- Check which restaurant you're logged into (shown in dashboard title)
- Check which restaurant you selected in order dropdown

### "Orders are going to wrong restaurant!"

**Fix**: The customer UI dropdown shows:
- Pizza Palace = Restaurant ID 1
- Burger Junction = Restaurant ID 2
- Sushi Master = Restaurant ID 3

Make sure the restaurant in dropdown matches the dashboard you're monitoring.

---

## 📊 Expected Flow

```
Customer UI                          Restaurant Dashboard
    |                                       |
    | Select "Pizza Palace"                 | Logged in as Pizza Palace
    | Place Order                           |
    |                                       |
    |----[Order for Restaurant 1]---------->|
    |                                       |
    |                              Notification appears!
    |                              🔔 Sound + Animation
```

---

## ✅ Quick Test Commands (API)

### Login to Pizza Palace Dashboard:
```bash
curl -X POST "http://localhost:8000/api/v1/restaurants/staff/login" \
  -H "Content-Type: application/json" \
  -d '{"email":"pizza@manager.com","password":"password123"}'
```

### Create Order for Pizza Palace:
```bash
# First get customer token (register/login)
# Then create order:
curl -X POST "http://localhost:8000/api/v1/orders" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_CUSTOMER_TOKEN" \
  -d '{
    "restaurant_id": 1,
    "delivery_address": "123 Test St",
    "items": [{"menu_item_id": 7, "quantity": 2}]
  }'
```

---

## 🎉 Success Checklist

Feature 4 is working if:

- ✅ Can login to any restaurant dashboard
- ✅ Quick login buttons work
- ✅ Dashboard shows correct restaurant name
- ✅ Connection status shows "✓ Connected"
- ✅ Creating order for Restaurant 1 → Shows in Restaurant 1 dashboard
- ✅ Creating order for Restaurant 2 → Shows in Restaurant 2 dashboard
- ✅ Notifications are restaurant-specific (no cross-leak)
- ✅ Sound alerts work
- ✅ Statistics update correctly

---

## 📝 Summary

**The Problem**: You were monitoring Test Restaurant (ID 5) but creating orders for Pizza Palace, Burger Junction, Sushi Master (IDs 1, 2, 3). Notifications are restaurant-specific!

**The Solution**:
1. ✅ Created staff accounts for all restaurants
2. ✅ Added quick login buttons for easy restaurant selection
3. ✅ Dashboard now shows which restaurant you're monitoring
4. ✅ You can now test all restaurants separately

**How to Test**:
1. Choose a restaurant to monitor (click quick login button)
2. Create order for THAT SAME restaurant from customer UI
3. Notification appears in dashboard within ~5 seconds

---

**Status**: ✅ ALL RESTAURANTS READY
**Last Updated**: October 5, 2025
