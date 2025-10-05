"""
Feature 4: Restaurant Order Notifications Redis Client
Redis pub/sub for real-time order notifications to restaurant dashboards
"""

import redis.asyncio as redis
from config import get_settings
import json
from datetime import datetime
from typing import Dict, Any

settings = get_settings()


async def get_redis():
    """Get Redis connection"""
    return redis.Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        max_connections=20
    )


async def publish_order_notification(restaurant_id: int, event_data: Dict[str, Any]):
    """
    Publish order notification to restaurant-specific channel
    All staff dashboards for this restaurant will receive the notification
    """
    r = await get_redis()
    channel = f"restaurant:{restaurant_id}:notifications"

    # Add timestamp and ensure proper formatting
    notification_data = {
        **event_data,
        "timestamp": datetime.utcnow().isoformat(),
        "channel": channel
    }

    await r.publish(channel, json.dumps(notification_data))
    await r.close()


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
    
    await publish_order_notification(restaurant_id, event_data)


async def publish_order_status_change(
    restaurant_id: int,
    order_id: int,
    old_status: str,
    new_status: str,
    customer_name: str
):
    """Publish order status change notification"""
    event_data = {
        "event_type": "status_change",
        "order_id": order_id,
        "restaurant_id": restaurant_id,
        "customer_name": customer_name,
        "old_status": old_status,
        "new_status": new_status,
        "created_at": datetime.utcnow().isoformat(),
        "message": f"Order #{order_id} status changed: {old_status} → {new_status}",
        "urgency": "normal"
    }
    
    await publish_order_notification(restaurant_id, event_data)


async def publish_order_cancelled(
    restaurant_id: int,
    order_id: int,
    customer_name: str,
    reason: str = "Customer cancelled"
):
    """Publish order cancellation notification"""
    event_data = {
        "event_type": "order_cancelled",
        "order_id": order_id,
        "restaurant_id": restaurant_id,
        "customer_name": customer_name,
        "reason": reason,
        "created_at": datetime.utcnow().isoformat(),
        "message": f"Order #{order_id} cancelled by {customer_name}",
        "urgency": "high"
    }
    
    await publish_order_notification(restaurant_id, event_data)


async def get_restaurant_stats(restaurant_id: int) -> Dict[str, Any]:
    """Get real-time restaurant statistics from Redis cache"""
    r = await get_redis()
    
    # Cache keys for restaurant stats
    stats_key = f"restaurant:{restaurant_id}:stats"
    
    try:
        cached_stats = await r.get(stats_key)
        if cached_stats:
            return json.loads(cached_stats)
    except Exception:
        pass
    
    # Default stats if not cached
    default_stats = {
        "orders_today": 0,
        "revenue_today": 0.0,
        "pending_orders": 0,
        "avg_prep_time": 25,
        "last_updated": datetime.utcnow().isoformat()
    }
    
    # Cache for 5 minutes
    await r.setex(stats_key, 300, json.dumps(default_stats))
    await r.close()
    
    return default_stats


async def update_restaurant_stats(restaurant_id: int, stats_update: Dict[str, Any]):
    """Update restaurant statistics in Redis cache"""
    r = await get_redis()
    stats_key = f"restaurant:{restaurant_id}:stats"
    
    try:
        # Get current stats
        current_stats = await get_restaurant_stats(restaurant_id)
        
        # Update with new data
        updated_stats = {**current_stats, **stats_update}
        updated_stats["last_updated"] = datetime.utcnow().isoformat()
        
        # Cache for 5 minutes
        await r.setex(stats_key, 300, json.dumps(updated_stats))
        
        # Also publish stats update to dashboard
        await publish_order_notification(restaurant_id, {
            "event_type": "stats_update",
            "restaurant_id": restaurant_id,
            "stats": updated_stats,
            "message": "Dashboard statistics updated"
        })
        
    except Exception as e:
        print(f"Error updating restaurant stats: {e}")
    finally:
        await r.close()
