# Feature 5: Customer Support Chat (WebSocket)

## ✅ Implementation Complete - Backend Ready!

### Communication Pattern: **WebSocket (Bi-directional, Persistent)**

---

## 🎯 Why WebSocket for Chat?

### Business Requirements:
- **Real-time messaging**: Near-instant delivery like WhatsApp/Messenger
- **Typing indicators**: Show when other person is typing
- **Read receipts**: Know when messages are read
- **Presence**: See who's online
- **Multiple concurrent chats**: Agents handle 5-10 chats simultaneously

### Technical Advantages:
- ✅ **Persistent connection**: One WebSocket per client, minimal overhead
- ✅ **Bi-directional**: Both client and server can initiate messages
- ✅ **Low latency**: Sub-second message delivery
- ✅ **Efficient**: No polling overhead, reduces QPS dramatically
- ✅ **Real-time events**: Typing, read receipts, presence all instant

### vs Other Patterns:
- ❌ **HTTP Polling**: Wasteful, high latency, high QPS
- ❌ **SSE**: Unidirectional only, can't send typing indicators from client
- ✅ **WebSocket**: Perfect for chat - bi-directional, persistent, efficient

---

## 🏗️ Architecture

### Components Implemented:

**1. Database Models** (`models/chat.py`):
- `ChatRoom`: Chat sessions with status (waiting/active/closed)
- `ChatMessage`: Individual messages with delivery/read status
- `ChatParticipant`: User participation with typing status

**2. WebSocket Manager** (`ws_manager.py`):
- Connection management (connect/disconnect)
- Message broadcasting (room-based, user-specific)
- Typing indicator tracking
- Presence management

**3. Chat Router** (`routers/chat.py`):
- REST endpoints for chat management
- WebSocket endpoint for real-time messaging
- Event handlers (message, typing, read receipts)

**4. Message Types**:
- Client → Server: `message`, `typing_start`, `typing_stop`, `read_receipt`
- Server → Client: `message_received`, `typing_indicator`, `message_read`, `chat_assigned`, `chat_closed`

---

## 📊 Data Flow

### 1. Chat Initiation:
```
Customer                    Backend                     Agent
    |                          |                          |
    |-- POST /chat/rooms ------>|                          |
    |   (initial_message)       |                          |
    |                          |                          |
    |<-- ChatRoom created ------|                          |
    |                          |                          |
    |                          |-- WebSocket broadcast -->|
    |                          |   (new_chat_waiting)     |
```

### 2. Real-time Messaging:
```
Customer WS                Backend                    Agent WS
    |                          |                          |
    |-- {type: "message"} ----->|                          |
    |                          |                          |
    |                          |-- Save to DB             |
    |                          |                          |
    |                          |-- Broadcast ------------->|
    |                          |   {type: "message_       |
    |                          |    received"}            |
```

### 3. Typing Indicators:
```
Customer WS                Backend                    Agent WS
    |                          |                          |
    |-- {type:              -->|                          |
    |   "typing_start"}        |                          |
    |                          |                          |
    |                          |-- Broadcast ------------->|
    |                          |   {type: "typing_        |
    |                          |    indicator"}           |
    |                          |                          |
    |-- {type:              -->|                          |
    |   "typing_stop"}         |                          |
    |                          |                          |
    |                          |-- Broadcast ------------->|
    |                          |   {is_typing: false}     |
```

### 4. Read Receipts:
```
Agent WS                   Backend                    Customer WS
    |                          |                          |
    |-- {type:              -->|                          |
    |   "read_receipt",        |                          |
    |   message_id: 123}       |                          |
    |                          |                          |
    |                          |-- Update DB status       |
    |                          |   (SENT -> READ)         |
    |                          |                          |
    |                          |-- Send to sender ------->|
    |                          |   {type: "message_       |
    |                          |    read"}                |
```

---

## 🔌 API Endpoints

### REST Endpoints:

**Create Chat Room** (Customer initiates support)
```http
POST /api/v1/chat/rooms
Authorization: Bearer {customer_token}

{
  "order_id": 1,
  "initial_message": "I have a question about my order"
}
```

**Get Chat Rooms** (User's chat history)
```http
GET /api/v1/chat/rooms
Authorization: Bearer {token}
```

**Get Chat Messages**
```http
GET /api/v1/chat/rooms/{chat_room_id}/messages
Authorization: Bearer {token}
```

**Assign Chat to Agent** (Agent claims chat)
```http
POST /api/v1/chat/rooms/{chat_room_id}/assign
Authorization: Bearer {agent_token}
```

**Close Chat**
```http
POST /api/v1/chat/rooms/{chat_room_id}/close
Authorization: Bearer {token}
```

### WebSocket Endpoint:

**Connect to Chat**
```
ws://localhost:8000/api/v1/chat/ws?token={jwt_token}
```

---

## 📡 WebSocket Message Format

### Client → Server:

**Send Message:**
```json
{
  "type": "message",
  "data": {
    "chat_room_id": 1,
    "message": "Hello, I need help"
  }
}
```

**Start Typing:**
```json
{
  "type": "typing_start",
  "data": {
    "chat_room_id": 1
  }
}
```

**Stop Typing:**
```json
{
  "type": "typing_stop",
  "data": {
    "chat_room_id": 1
  }
}
```

**Mark as Read:**
```json
{
  "type": "read_receipt",
  "data": {
    "chat_room_id": 1,
    "message_id": 42
  }
}
```

**Subscribe to Chat:**
```json
{
  "type": "subscribe",
  "data": {
    "chat_room_id": 1
  }
}
```

### Server → Client:

**Message Received:**
```json
{
  "type": "message_received",
  "data": {
    "message_id": 42,
    "chat_room_id": 1,
    "sender_id": 3,
    "sender_name": "John Doe",
    "message": "Hello, I need help",
    "status": "sent",
    "created_at": "2025-10-05T10:00:00Z"
  }
}
```

**Typing Indicator:**
```json
{
  "type": "typing_indicator",
  "data": {
    "chat_room_id": 1,
    "user_id": 3,
    "user_name": "John Doe",
    "is_typing": true
  }
}
```

**Message Read:**
```json
{
  "type": "message_read",
  "data": {
    "message_id": 42,
    "chat_room_id": 1,
    "read_by": 5,
    "read_at": "2025-10-05T10:01:00Z"
  }
}
```

**Chat Assigned:**
```json
{
  "type": "chat_assigned",
  "data": {
    "chat_room_id": 1,
    "agent_id": 5,
    "agent_name": "Support Agent"
  }
}
```

---

## 🔧 Connection Manager Features

**Connection Management:**
- Multiple connections per user (mobile + desktop)
- Automatic cleanup on disconnect
- Presence tracking (online/offline)

**Room Subscriptions:**
- Subscribe/unsubscribe from chat rooms
- Targeted message broadcasting
- Efficient fan-out to participants

**Typing Indicators:**
- Auto-cleanup after 10 seconds
- Exclude sender from broadcasts
- Stale indicator removal

---

## 🎯 Scalability Considerations

### Current Implementation:
- In-memory connection management
- Single-server architecture
- Suitable for moderate load

### Future Scaling (If Needed):

**Horizontal Scaling:**
```
Load Balancer
     │
     ├─ FastAPI Instance 1 (Sticky Sessions)
     │  └─ WebSocket Connections
     │
     ├─ FastAPI Instance 2
     │  └─ WebSocket Connections
     │
     └─ Shared Redis Pub/Sub
        └─ Fan-out messages across servers
```

**With Redis Pub/Sub:**
- Each server subscribes to Redis channels
- Messages published to Redis
- Redis broadcasts to all servers
- Servers push to their WebSocket clients

**Load Characteristics:**
- 5-10 concurrent chats per agent
- ~100-500 active WebSocket connections
- Low QPS (only when users type)
- Minimal bandwidth (text only)

---

## 🧪 Testing the Implementation

### Step 1: Start Backend
```bash
cd backend
python main.py
```

### Step 2: Test WebSocket Connection

**Using wscat (if installed):**
```bash
# Get token first
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@admin.com","password":"password"}' \
  | jq -r '.access_token')

# Connect to WebSocket
wscat -c "ws://localhost:8000/api/v1/chat/ws?token=$TOKEN"
```

**Using JavaScript (in browser console):**
```javascript
const token = localStorage.getItem('token');
const ws = new WebSocket(`ws://localhost:8000/api/v1/chat/ws?token=${token}`);

ws.onopen = () => {
  console.log('Connected to chat!');

  // Send a message
  ws.send(JSON.stringify({
    type: 'message',
    data: {
      chat_room_id: 1,
      message: 'Hello from WebSocket!'
    }
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  console.log('Received:', data);
};
```

### Step 3: Create Chat Room
```bash
curl -X POST http://localhost:8000/api/v1/chat/rooms \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "order_id": 1,
    "initial_message": "I need help with my order"
  }'
```

---

## ✅ Implementation Status

### ✅ Completed:
- Database models (ChatRoom, ChatMessage, ChatParticipant)
- WebSocket connection manager
- Message broadcasting system
- Typing indicators
- Read receipts
- Chat room management (create, assign, close)
- REST API endpoints
- WebSocket event handlers

### 📝 Next Steps (Frontend):
- Customer chat UI (chat bubble interface)
- Agent dashboard (multi-chat interface)
- Typing indicator animations
- Sound notifications
- Unread message badges

---

## 🎨 UI Design Suggestions

### Customer Chat Interface:
```
┌─────────────────────────────┐
│  Support Chat          [×]  │
├─────────────────────────────┤
│                             │
│  Agent: John (typing...)    │
│                             │
│  ┌─────────────────┐       │
│  │ How can I help? │       │
│  └─────────────────┘       │
│         10:30 AM   ✓✓      │
│                             │
│           ┌─────────────┐   │
│           │ I need help │   │
│           │ with order  │   │
│           └─────────────┘   │
│                  10:31 AM    │
│                             │
├─────────────────────────────┤
│ [Type a message...     Send]│
└─────────────────────────────┘
```

### Agent Dashboard:
```
┌─────────────────────────────────────┐
│  Active Chats (3)                   │
├─────────────────────────────────────┤
│ [Chat 1] John Doe                   │
│ Last: "I need help..."   2 unread   │
├─────────────────────────────────────┤
│ [Chat 2] Jane Smith (typing...)     │
│ Last: "Thanks!"         0 unread    │
├─────────────────────────────────────┤
│ [Chat 3] Bob Wilson                 │
│ Last: "Order issue"      1 unread   │
└─────────────────────────────────────┘
```

---

## 📚 Key Features Implemented

1. ✅ **Real-time Messaging**: Instant bi-directional communication
2. ✅ **Typing Indicators**: See when the other person is typing
3. ✅ **Read Receipts**: Know when messages are read (✓✓)
4. ✅ **Multi-client Support**: Same user on multiple devices
5. ✅ **Presence**: Track who's online
6. ✅ **Chat Assignment**: Agents can claim waiting chats
7. ✅ **Chat History**: Persistent message storage
8. ✅ **System Messages**: Automated notifications (agent joined, chat closed)

---

**Status**: ✅ **BACKEND COMPLETE - READY FOR FRONTEND**
**Pattern**: WebSocket (Bi-directional, Persistent)
**Last Updated**: October 5, 2025
**Next**: Build customer and agent chat UIs
