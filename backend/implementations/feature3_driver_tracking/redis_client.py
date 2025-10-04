"""
Feature 3: Driver Location Tracking Redis Client
Redis pub/sub for real-time location broadcasting
"""

import redis.asyncio as redis
from config import get_settings
import json
from datetime import datetime

settings = get_settings()


async def get_redis():
    """Get Redis connection"""
    return redis.Redis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        max_connections=10
    )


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
    await r.close()


async def subscribe_driver_location(order_id: int):
    """Subscribe to driver location updates for specific order"""
    r = await get_redis()
    pubsub = r.pubsub()
    channel = f"driver:order:{order_id}"
    await pubsub.subscribe(channel)
    return pubsub
