import redis.asyncio as redis
from config import get_settings
from datetime import datetime
import json

settings = get_settings()

# Redis connection pool for pub/sub
redis_pool = None


async def get_redis():
    """Get Redis connection"""
    global redis_pool
    if redis_pool is None:
        redis_pool = redis.ConnectionPool.from_url(
            settings.REDIS_URL,
            decode_responses=True,
            max_connections=50
        )
    return redis.Redis(connection_pool=redis_pool)


async def publish_order_update(order_id: int, status: str, message: str):
    """Publish order status update to Redis channel"""
    r = await get_redis()
    channel = f"order:{order_id}"

    event_data = {
        "order_id": order_id,
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "message": message
    }

    await r.publish(channel, json.dumps(event_data))
    # Don't close - connection returns to pool automatically


async def subscribe_order_updates(order_id: int):
    """Subscribe to order status updates"""
    r = await get_redis()
    pubsub = r.pubsub()
    channel = f"order:{order_id}"
    await pubsub.subscribe(channel)
    return pubsub


async def publish_driver_location(order_id: int, driver_id: int, driver_name: str, latitude: float, longitude: float):
    """Publish driver location update to Redis channel for specific order"""
    r = await get_redis()
    channel = f"driver:order:{order_id}"

    event_data = {
        "order_id": order_id,
        "driver_id": driver_id,
        "driver_name": driver_name,
        "latitude": latitude,
        "longitude": longitude,
        "timestamp": datetime.utcnow().isoformat(),
        "message": f"Driver location updated: ({latitude:.6f}, {longitude:.6f})"
    }

    await r.publish(channel, json.dumps(event_data))
    # Don't close - connection returns to pool automatically


async def subscribe_driver_location(order_id: int):
    """Subscribe to driver location updates for specific order"""
    r = await get_redis()
    pubsub = r.pubsub()
    channel = f"driver:order:{order_id}"
    await pubsub.subscribe(channel)
    return pubsub


# Restaurant Notification Functions
async def publish_restaurant_notification(restaurant_id: int, event_data: dict):
    """Publish order notification to restaurant-specific channel"""
    r = await get_redis()
    channel = f"restaurant:{restaurant_id}:notifications"

    notification_data = {
        **event_data,
        "timestamp": datetime.utcnow().isoformat(),
        "channel": channel
    }

    await r.publish(channel, json.dumps(notification_data))
    # Don't close - connection returns to pool automatically


async def subscribe_restaurant_notifications(restaurant_id: int):
    """Subscribe to order notifications for specific restaurant"""
    r = await get_redis()
    pubsub = r.pubsub()
    channel = f"restaurant:{restaurant_id}:notifications"
    await pubsub.subscribe(channel)
    return pubsub


async def publish_new_order_notification(
    restaurant_id: int,
    order_id: int,
    customer_name: str,
    total_amount: float,
    delivery_address: str,
    items: list,
    urgency: str = "normal"
):
    """Publish new order notification with structured data"""
    event_data = {
        "event_type": "new_order",
        "order_id": order_id,
        "restaurant_id": restaurant_id,
        "customer_name": customer_name,
        "total_amount": total_amount,
        "delivery_address": delivery_address,
        "items": items,
        "status": "pending",
        "created_at": datetime.utcnow().isoformat(),
        "message": f"New order #{order_id} from {customer_name} - ${total_amount:.2f}",
        "urgency": urgency,
        "sound_alert": urgency in ["high", "urgent"]
    }
    
    await publish_restaurant_notification(restaurant_id, event_data)
