# Feature 5: WebSocket Chat - Testing Guide

## 🚀 Quick Test (2-Person Chat Simulation)

### Setup:

1. **Ensure backend is running:**
   ```bash
   cd backend
   python main.py
   ```

2. **Open frontend:**
   ```
   http://localhost:8080/chat.html
   ```

---

## 📝 Test Scenario 1: Single User Chat (Basic Test)

### Step 1: Login as Customer
1. Open `http://localhost:8080/chat.html`
2. Login with:
   - Email: `admin@admin.com`
   - Password: `password`
3. Click "Login to Chat"

### Step 2: Create New Chat
1. Click "+ Start New Chat" button
2. A new chat room will be created
3. Initial message "Hi, I need help with my order" is sent
4. You'll see:
   - Chat interface opens
   - Status: "Connected" (green dot)
   - Your message appears on the right (blue bubble)

### Step 3: Send Messages
1. Type a message in the input box
2. Press Enter or click "Send"
3. Message appears immediately
4. Notice the checkmark (✓) for "sent" status

### Expected Results:
- ✅ WebSocket connects (green status)
- ✅ Messages appear in chat
- ✅ Messages show on right side (sent)
- ✅ Timestamps displayed
- ✅ Single checkmark (✓) for sent

---

## 👥 Test Scenario 2: Two-Person Chat (Full Test)

### Step 1: Open Two Browser Windows

**Window 1 - Customer:**
1. Open: `http://localhost:8080/chat.html`
2. Login as: `admin@admin.com` / `password`
3. Click "+ Start New Chat"
4. Send message: "Hello, I need help!"

**Window 2 - Agent:**
1. Open NEW incognito/private window: `http://localhost:8080/chat.html`
2. **Register new user** (or use existing):
   - Go to: `http://localhost:8080/index.html` in incognito
   - Register as: `agent@test.com` / `password` / "Support Agent"
3. Go back to: `http://localhost:8080/chat.html` in incognito
4. Login as: `agent@test.com` / `password`
5. You'll see the customer's chat in "Your Chats"
6. Click on "Chat #1" to open it

### Step 2: Assign Chat to Agent (API Call)

From agent window, open browser console (F12) and run:
```javascript
const token = localStorage.getItem('token');
fetch('http://localhost:8000/api/v1/chat/rooms/1/assign', {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${token}` }
}).then(r => r.json()).then(console.log);
```

Or use curl:
```bash
# Get agent token first by logging in
curl -X POST http://localhost:8000/api/v1/chat/rooms/1/assign \
  -H "Authorization: Bearer AGENT_TOKEN"
```

### Step 3: Test Real-time Messaging

**From Customer Window:**
1. Type: "Is anyone there?"
2. Press Enter

**From Agent Window:**
1. You should see the message appear INSTANTLY on the left
2. Type response: "Yes, how can I help?"
3. Press Enter

**From Customer Window:**
1. Agent's message appears INSTANTLY on the right

### Step 4: Test Typing Indicators

**From Customer Window:**
1. Start typing (don't send yet)
2. Watch the agent window

**From Agent Window:**
1. You should see typing dots appear at bottom (animated)
2. Shows "..." indicator

**From Customer Window:**
1. Stop typing for 2 seconds
2. Watch agent window - dots disappear

### Step 5: Test Read Receipts

**From Customer Window:**
1. Send a message
2. Notice single checkmark (✓) - "sent"

**From Agent Window:**
1. Open the chat (if not already)
2. Read receipt is sent automatically

**From Customer Window:**
1. Watch checkmark change to double (✓✓) - "delivered"
2. Then green double checkmark - "read"

---

## 🎯 What to Test:

### Real-time Messaging:
- ✅ Messages appear instantly (sub-second)
- ✅ Sent messages on right (blue)
- ✅ Received messages on left (white)
- ✅ Timestamps displayed
- ✅ Sound notification on receive

### Typing Indicators:
- ✅ Dots appear when other person types
- ✅ Dots disappear after 2 seconds of no typing
- ✅ Smooth animation (3 dots bouncing)

### Read Receipts:
- ✅ Single checkmark (✓) = sent
- ✅ Double checkmark (✓✓) = delivered
- ✅ Green double checkmark = read

### WebSocket Connection:
- ✅ Green dot = connected
- ✅ Red dot = disconnected
- ✅ Auto-reconnect after disconnect (3 seconds)

### Chat Management:
- ✅ Create new chat
- ✅ List all chats
- ✅ Switch between chats
- ✅ Close chat
- ✅ System messages ("Agent joined", "Chat closed")

---

## 🐛 Troubleshooting

### "WebSocket connection failed"
1. Check backend is running: `curl http://localhost:8000/health`
2. Check browser console for errors (F12)
3. Verify token is valid: `localStorage.getItem('token')`

### "Messages not appearing"
1. Check WebSocket status (should be green)
2. Verify chat room is subscribed
3. Check browser console for errors
4. Ensure both users are in same chat room

### "Typing indicators not working"
1. Must be in same chat room
2. Must type for at least 1 second
3. Auto-stops after 2 seconds of no typing

### "Read receipts not working"
1. Recipient must open the chat
2. Auto-sent when chat is active
3. Only works for received messages (not your own)

---

## 📊 Expected Behavior

### Message Flow:
```
Customer Types → WebSocket → Backend → WebSocket → Agent Sees
     ↓                                                  ↓
  Sent (✓)                                         Delivered (✓✓)
                                                         ↓
                                                    Read (✓✓ green)
```

### Typing Flow:
```
Customer Types → Start Typing Event → Backend → Agent Sees "..."
     ↓
Stops Typing (2s) → Stop Typing Event → Backend → Dots Disappear
```

---

## 🎨 UI Features

### Customer Chat:
- WhatsApp-style bubbles
- Blue for sent, white for received
- Typing animation (3 bouncing dots)
- Read receipts (✓ ✓✓ ✓✓)
- Sound notification
- Auto-scroll to bottom

### Chat List:
- Shows all user's chats
- Active chat highlighted
- Status (waiting/active/closed)
- Click to switch chats

---

## 📝 API Testing (Optional)

### Create Chat:
```bash
curl -X POST http://localhost:8000/api/v1/chat/rooms \
  -H "Authorization: Bearer TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"initial_message": "Test chat"}'
```

### Get Chats:
```bash
curl http://localhost:8000/api/v1/chat/rooms \
  -H "Authorization: Bearer TOKEN"
```

### Get Messages:
```bash
curl http://localhost:8000/api/v1/chat/rooms/1/messages \
  -H "Authorization: Bearer TOKEN"
```

### Assign to Agent:
```bash
curl -X POST http://localhost:8000/api/v1/chat/rooms/1/assign \
  -H "Authorization: Bearer AGENT_TOKEN"
```

### Close Chat:
```bash
curl -X POST http://localhost:8000/api/v1/chat/rooms/1/close \
  -H "Authorization: Bearer TOKEN"
```

---

## ✅ Success Checklist

Feature 5 is working if:

- ✅ WebSocket connects (green indicator)
- ✅ Messages send instantly
- ✅ Messages receive instantly
- ✅ Typing indicators work
- ✅ Read receipts update
- ✅ Multiple chats supported
- ✅ Chat history loads
- ✅ Sound notifications play
- ✅ Auto-reconnect works
- ✅ UI is responsive

---

## 🚀 Quick 30-Second Test

1. Open chat: http://localhost:8080/chat.html
2. Login: admin@admin.com / password
3. Click "+ Start New Chat"
4. Send message: "Test"
5. See message appear ✅
6. See checkmark (✓) ✅
7. See green status indicator ✅

**Working!** 🎉

---

**Status**: ✅ Ready to Test
**Last Updated**: October 5, 2025
