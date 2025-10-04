# Feature 2: Order Tracking for Customers

## Communication Pattern: SSE (Server-Sent Events)

### Business Requirement
Customers expect real-time order status updates (Confirmed → Preparing → Ready → Picked up → Delivered) without repeatedly refreshing the page.

### Technical Implementation
- **Pattern**: Server-Sent Events (SSE) - One-way persistent connection from server to client
- **Infrastructure**: Redis Pub/Sub for broadcasting status changes
- **Endpoints**:
  - `POST /api/v1/orders` - Create new order
  - `GET /api/v1/orders` - List user's orders
  - `GET /api/v1/orders/{id}` - Get specific order
  - `PUT /api/v1/orders/{id}/status` - Update order status (admin/testing)
  - `GET /api/v1/orders/{id}/stream?token=<jwt>` - **SSE endpoint for real-time updates**

### How SSE Works
1. Client opens persistent EventSource connection to `/orders/{id}/stream`
2. Server immediately sends current order status
3. When order status changes, backend publishes to Redis channel `order:{id}`
4. All connected SSE clients listening to that order receive instant update
5. Connection auto-reconnects if network drops

### Files
- `orders.py` - Order management and SSE streaming router
- `models.py` - Order and OrderItem models with status enum
- `schemas.py` - Pydantic schemas for orders
- `redis_client.py` - Redis pub/sub utilities for broadcasting

### User Experience Impact
- Updates arrive instantly without polling
- Feels "live" - customers see progress in real-time
- Reduced server load compared to polling every 30-120 seconds
- Better battery life on mobile (persistent connection vs repeated requests)

### Scalability
- **With 1000+ concurrent users**:
  - SSE: ~1000 open streams
  - Polling (every 30s): ~33 QPS baseline + spikes
- Redis pub/sub handles message broadcasting efficiently
- Event filters ensure users only get updates for their orders
- Keep-alive pings maintain connection health
- Last-Event-ID support for reconnection recovery

### Key Design Decisions
1. **Token via query parameter**: EventSource doesn't support custom headers
2. **Redis pub/sub**: Decouples status updates from SSE connections
3. **Auto-reconnect**: Client automatically reconnects on network issues
4. **Status timeline**: Visual history of all status changes with timestamps
