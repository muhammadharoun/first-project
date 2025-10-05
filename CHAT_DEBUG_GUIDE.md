# Chat Feature Debug & Testing Guide

## 🎯 Updated Testing Flow (With Debug Logging)

### Prerequisites
- Backend running on http://localhost:8000
- Frontend served on http://localhost:8080

### Step-by-Step Test (2 Windows)

---

## Window 1: Customer

### 1. Open Chat & Login
```
URL: http://localhost:8080/chat.html
Email: testcustomer@example.com
Password: password123
```

### 2. Open Browser Console (F12)
**IMPORTANT**: Keep console open to see debug logs

### 3. Create New Chat
Click **"+ Start New Chat"** button

**Expected Console Logs:**
```
[CHAT] Subscribing to chat room 1
[CHAT] Subscription message sent for room 1
[CHAT] Received WS message: subscribed {chat_room_id: 1, user_id: X, message: "..."}
[CHAT] Successfully subscribed to room 1
```

### 4. Send Test Message
Type: "Hello, I need help!"
Press Enter

**Expected Console Logs:**
```
[CHAT] Sending message to room 1: Hello, I need help!
```

---

## Window 2: Agent (Incognito/Private)

### 1. Open Chat in Incognito
```
URL: http://localhost:8080/chat.html (in incognito/private window)
Email: agent@support.com  (or register new account)
Password: password123
```

### 2. Open Browser Console (F12)

### 3. Check for Waiting Chat
You should see:
- **"Chat #1"** in the "Your Chats" section
- Status: **"waiting"**
- Label: **"Customer chat - Waiting for agent"**
- Button: **"Assign to Me"**

**Expected Console Logs:**
```
[CHAT] Received WS message: new_chat_waiting {...}
[CHAT] New chat waiting, reloading rooms
```

### 4. Assign Chat
Click **"Assign to Me"** button on Chat #1

**Expected Console Logs:**
```
[CHAT] Subscribing to chat room 1
[CHAT] Subscription message sent for room 1
[CHAT] Received WS message: subscribed {chat_room_id: 1, ...}
[CHAT] Successfully subscribed to room 1
```

### 5. Send Reply
Type: "How can I help you?"
Press Enter

**Expected Console Logs:**
```
[CHAT] Sending message to room 1: How can I help you?
```

---

## Window 1: Customer (Check)

**Expected to see immediately:**
- Agent's message appears on the LEFT (white bubble)
- Sound notification plays

**Expected Console Logs:**
```
[CHAT] Received WS message: message_received {chat_room_id: 1, message: "How can I help you?", ...}
[CHAT] Message received in room 1: How can I help you?
```

---

## Window 2: Agent (Check)

**Expected to see immediately:**
- Customer's message "Hello, I need help!" on the LEFT (white bubble)

---

## 🔍 Debugging Common Issues

### Issue 1: "WebSocket not ready, cannot subscribe"

**Console shows:**
```
[CHAT] WebSocket not ready, cannot subscribe
```

**Solution:**
- Wait 2-3 seconds for WebSocket to connect
- Look for green status indicator
- Check backend is running: `curl http://localhost:8000/health`

---

### Issue 2: Agent can't see customer's chat

**Check in Agent Console:**
```javascript
// Run this in browser console (F12)
const token = localStorage.getItem('token');
fetch('http://localhost:8000/api/v1/chat/rooms', {
    headers: { 'Authorization': `Bearer ${token}` }
})
.then(r => r.json())
.then(rooms => console.log('Rooms:', rooms));
```

**Expected Output:**
```javascript
Rooms: [
  {
    id: 1,
    customer_id: X,
    agent_id: null,
    status: "waiting",
    ...
  }
]
```

If empty, customer didn't create chat successfully.

---

### Issue 3: Messages not appearing in real-time

**Customer sends message, agent doesn't see it:**

**Check Customer Console:**
```
[CHAT] Sending message to room 1: Test
```
✅ Message sent

**Check Agent Console:**
Should see:
```
[CHAT] Received WS message: message_received {...}
```

**If missing:**
1. Agent not subscribed to room
2. WebSocket disconnected
3. Backend not broadcasting

**Verify subscription:**
```javascript
// Run in browser console
ws.readyState  // Should be 1 (OPEN)
```

---

### Issue 4: "Assign to Me" button doesn't appear

**Possible causes:**
1. Chat already assigned (agent_id is set)
2. You're the customer (can't assign your own chat)
3. Status is not "waiting"

**Check in console:**
```javascript
const token = localStorage.getItem('token');
fetch('http://localhost:8000/api/v1/chat/rooms', {
    headers: { 'Authorization': `Bearer ${token}` }
})
.then(r => r.json())
.then(rooms => {
    rooms.forEach(r => {
        console.log(`Room ${r.id}: agent_id=${r.agent_id}, status=${r.status}`);
    });
});
```

---

## 🎯 Backend Debug Logs

### Check Backend Console

When customer creates chat:
```
User X connected. Total connections: 1
User X subscribed to chat room 1
```

When agent assigns chat:
```
User Y connected. Total connections: 1
User Y subscribed to chat room 1
```

When customer sends message:
```
# Backend should broadcast to all subscribed users in room 1
```

---

## 📊 WebSocket Message Flow

### Customer creates chat & sends "Hello"
```
Customer → Backend: {"type": "subscribe", "data": {"chat_room_id": 1}}
Backend → Customer: {"type": "subscribed", "data": {...}}

Customer → Backend: {"type": "message", "data": {"chat_room_id": 1, "message": "Hello"}}
Backend → Customer: {"type": "message_received", "data": {...}}
Backend → Agent: {"type": "message_received", "data": {...}}  # If agent subscribed
```

### Agent assigns and replies
```
Agent → Backend: HTTP POST /chat/rooms/1/assign
Backend → Customer: {"type": "chat_assigned", "data": {...}}

Agent → Backend: {"type": "subscribe", "data": {"chat_room_id": 1}}
Backend → Agent: {"type": "subscribed", "data": {...}}

Agent → Backend: {"type": "message", "data": {"chat_room_id": 1, "message": "How can I help?"}}
Backend → Agent: {"type": "message_received", "data": {...}}
Backend → Customer: {"type": "message_received", "data": {...}}
```

---

## ✅ Success Indicators

### Customer Window
- ✅ Green status dot (connected)
- ✅ Console shows "Successfully subscribed to room X"
- ✅ Messages appear on RIGHT (blue bubbles)
- ✅ Agent messages appear on LEFT (white bubbles)

### Agent Window
- ✅ Green status dot (connected)
- ✅ Sees customer's waiting chat
- ✅ "Assign to Me" button visible
- ✅ Console shows "Successfully subscribed to room X"
- ✅ Customer messages appear on LEFT (white bubbles)
- ✅ Own messages appear on RIGHT (blue bubbles)

---

## 🆘 Still Not Working?

### 1. Check WebSocket Status
```javascript
// In browser console (both windows)
console.log('WS State:', ws.readyState);
// 0 = CONNECTING, 1 = OPEN, 2 = CLOSING, 3 = CLOSED
```

### 2. Check Subscriptions (Backend)
Look at backend console for:
```
User X subscribed to chat room 1
```

If missing, subscription message isn't reaching backend.

### 3. Force Resubscribe
```javascript
// In browser console
ws.send(JSON.stringify({
    type: 'subscribe',
    data: { chat_room_id: 1 }
}));
```

### 4. Check Database
```bash
docker exec haroon_postgres psql -U haroon -d communication_patterns \
  -c "SELECT id, customer_id, agent_id, status FROM chat_rooms;"
```

### 5. Restart Backend
```bash
cd backend
python main.py
```

---

## 📝 Quick Verification Script

Run this in **both** customer and agent consoles:

```javascript
console.log('=== Chat Debug Info ===');
console.log('User:', JSON.parse(localStorage.getItem('user')));
console.log('Token:', localStorage.getItem('token') ? 'Present' : 'Missing');
console.log('WS State:', ws ? ws.readyState : 'Not created');
console.log('Current Room:', currentChatRoom);
```

**Expected Output:**
```
=== Chat Debug Info ===
User: {id: X, email: "...", ...}
Token: Present
WS State: 1
Current Room: {id: 1, ...}
```

---

## 🎉 Working Checklist

- [ ] Backend running (http://localhost:8000/health returns OK)
- [ ] Customer logged in (testcustomer@example.com)
- [ ] Customer sees green status dot
- [ ] Customer creates chat successfully
- [ ] Customer console shows "Successfully subscribed to room X"
- [ ] Agent logged in (agent@support.com)
- [ ] Agent sees customer's chat with "Assign to Me" button
- [ ] Agent assigns chat successfully
- [ ] Agent console shows "Successfully subscribed to room X"
- [ ] Customer sends message → Agent sees it immediately
- [ ] Agent sends message → Customer sees it immediately
- [ ] Both see messages in correct colors (sent=blue, received=white)

**If all checked: Feature 5 is working! 🎉**

---

**Last Updated:** October 5, 2025
