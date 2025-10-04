"""
Feature 3: Driver Location Tracking API Routes
SSE-based real-time location streaming
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
import asyncio
import json
from datetime import datetime

from database import get_db
from models.driver import Driver, DriverLocation
from models.order import Order
from schemas.driver import DriverLocationUpdate, DriverLocationResponse, DriverLocationEvent
from redis_client import publish_driver_location, subscribe_driver_location

router = APIRouter(prefix="/drivers", tags=["drivers"])


@router.post("/location", response_model=DriverLocationResponse, status_code=status.HTTP_201_CREATED)
async def update_driver_location(
    location_data: DriverLocationUpdate,
    db: Session = Depends(get_db)
):
    """
    Driver app posts GPS location every 10-15 seconds
    This endpoint saves the location and broadcasts it via Redis to customers tracking their order
    """
    # Verify driver exists
    driver = db.query(Driver).filter(Driver.id == location_data.driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    # Save location to database
    new_location = DriverLocation(
        driver_id=location_data.driver_id,
        latitude=location_data.latitude,
        longitude=location_data.longitude
    )
    db.add(new_location)
    db.commit()
    db.refresh(new_location)

    # If driver is on a delivery, broadcast location to customers tracking that order
    if location_data.order_id:
        order = db.query(Order).filter(Order.id == location_data.order_id).first()
        if order and order.driver_id == location_data.driver_id:
            # Publish location update via Redis pub/sub
            await publish_driver_location(
                order_id=location_data.order_id,
                driver_id=driver.id,
                driver_name=driver.name,
                latitude=location_data.latitude,
                longitude=location_data.longitude
            )

    return DriverLocationResponse.model_validate(new_location)


@router.get("/orders/{order_id}/location/stream")
async def stream_driver_location(
    order_id: int,
    token: str,
    db: Session = Depends(get_db)
):
    """
    SSE endpoint for customers to track driver location in real-time
    Stream continues for ~30-45 minutes until delivery completes
    """
    # Manually verify token since EventSource doesn't support custom headers
    from auth import verify_token
    try:
        payload = verify_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Verify order exists and belongs to user
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user_id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Check if order has a driver assigned
    if not order.driver_id:
        raise HTTPException(status_code=400, detail="No driver assigned to this order yet")

    driver = db.query(Driver).filter(Driver.id == order.driver_id).first()

    async def event_generator():
        """Generate SSE events for driver location updates"""
        # Send initial connection event
        yield {
            "event": "connected",
            "data": json.dumps({
                "message": "Connected to driver location tracking",
                "order_id": order_id,
                "driver_id": driver.id,
                "driver_name": driver.name
            })
        }

        # Send current driver location if available
        latest_location = db.query(DriverLocation).filter(
            DriverLocation.driver_id == driver.id
        ).order_by(DriverLocation.timestamp.desc()).first()

        if latest_location:
            yield {
                "event": "location",
                "data": json.dumps({
                    "order_id": order_id,
                    "driver_id": driver.id,
                    "driver_name": driver.name,
                    "latitude": latest_location.latitude,
                    "longitude": latest_location.longitude,
                    "timestamp": latest_location.timestamp.isoformat(),
                    "message": f"Driver current location: ({latest_location.latitude:.6f}, {latest_location.longitude:.6f})"
                })
            }

        # Subscribe to Redis pub/sub for real-time location updates
        pubsub = await subscribe_driver_location(order_id)

        try:
            # Listen for location updates
            async for message in pubsub.listen():
                if message["type"] == "message":
                    # Forward the location update to SSE client
                    yield {
                        "event": "location",
                        "data": message["data"]
                    }

                # Send keep-alive comment every 15 seconds
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            # Client disconnected
            await pubsub.unsubscribe()
            await pubsub.close()
        finally:
            await pubsub.unsubscribe()
            await pubsub.close()

    return EventSourceResponse(event_generator())


@router.post("/simulate-movement/{driver_id}/{order_id}")
async def simulate_driver_movement(
    driver_id: int,
    order_id: int,
    db: Session = Depends(get_db)
):
    """
    Simulate driver movement for testing (moves from current location towards destination)
    In production, this would be the actual driver app posting real GPS data
    """
    driver = db.query(Driver).filter(Driver.id == driver_id).first()
    if not driver:
        raise HTTPException(status_code=404, detail="Driver not found")

    # Get last location or start at default
    latest_location = db.query(DriverLocation).filter(
        DriverLocation.driver_id == driver_id
    ).order_by(DriverLocation.timestamp.desc()).first()

    if latest_location:
        # Move slightly northeast (simulate movement)
        new_lat = latest_location.latitude + 0.001
        new_lng = latest_location.longitude + 0.001
    else:
        # Start at default location (can be customized)
        new_lat = 31.5  # Example coordinates
        new_lng = 34.5

    # Create location update
    location_update = DriverLocationUpdate(
        driver_id=driver_id,
        latitude=new_lat,
        longitude=new_lng,
        order_id=order_id
    )

    # Update location (this will also broadcast via Redis)
    result = await update_driver_location(location_update, db)

    return {
        "message": "Driver location simulated",
        "location": result
    }
