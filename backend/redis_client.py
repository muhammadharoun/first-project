import redis.asyncio as redis
from config import get_settings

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
            max_connections=10
        )
    return redis.Redis(connection_pool=redis_pool)


async def publish_order_update(order_id: int, status: str, message: str):
    """Publish order status update to Redis channel"""
    r = await get_redis()
    channel = f"order:{order_id}"
    import json
    from datetime import datetime

    event_data = {
        "order_id": order_id,
        "status": status,
        "timestamp": datetime.utcnow().isoformat(),
        "message": message
    }

    await r.publish(channel, json.dumps(event_data))
    await r.close()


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
    import json
    from datetime import datetime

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
