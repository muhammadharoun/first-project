"""
Feature 4: Restaurant Order Notifications API Routes
SSE-based real-time order notifications for restaurant dashboards
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional

from database import get_db
from models.restaurant import Restaurant, MenuItem, RestaurantStaff, OrderNotification
from models.order import Order, OrderItem, OrderStatus
from models.user import User
from schemas.restaurant import (
    RestaurantResponse, StaffRegister, StaffLogin, StaffResponse, OrderNotificationEvent,
    NotificationAcknowledge, RestaurantDashboardData, OrderSummary
)
from redis_client import (
    subscribe_restaurant_notifications, publish_new_order_notification
)
from auth import create_access_token, verify_token

router = APIRouter(prefix="/restaurants", tags=["restaurants"])


# Restaurant Management
@router.post("/register")
async def register_restaurant(
    restaurant_data: dict,
    db: Session = Depends(get_db)
):
    """Register a new restaurant"""
    new_restaurant = Restaurant(
        name=restaurant_data["name"],
        address=restaurant_data["address"],
        phone=restaurant_data.get("phone"),
        cuisine_type=restaurant_data.get("cuisine_type"),
        rating=0.0,
        is_active=True
    )
    
    db.add(new_restaurant)
    db.commit()
    db.refresh(new_restaurant)
    
    return {
        "message": "Restaurant registered successfully",
        "restaurant": RestaurantResponse.model_validate(new_restaurant)
    }


# Restaurant Staff Management
@router.post("/staff/register")
async def register_staff(
    staff_data: StaffRegister,
    db: Session = Depends(get_db)
):
    """Register new restaurant staff member"""
    # Check if email already exists
    existing_staff = db.query(RestaurantStaff).filter(
        RestaurantStaff.email == staff_data.email
    ).first()
    
    if existing_staff:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Verify restaurant exists
    restaurant = db.query(Restaurant).filter(Restaurant.id == staff_data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Create new staff member (in production, hash the password)
    new_staff = RestaurantStaff(
        restaurant_id=staff_data.restaurant_id,
        name=staff_data.name,
        email=staff_data.email,
        password_hash=staff_data.password,  # In production: bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        role=staff_data.role
    )
    
    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)
    
    return {
        "message": "Staff member registered successfully",
        "staff": StaffResponse.model_validate(new_staff)
    }


@router.post("/staff/login")
async def staff_login(
    credentials: StaffLogin,
    db: Session = Depends(get_db)
):
    """Restaurant staff login for dashboard access"""
    staff = db.query(RestaurantStaff).filter(
        RestaurantStaff.email == credentials.email,
        RestaurantStaff.is_active == True
    ).first()
    
    if not staff:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # For demo purposes, we're storing password as plain text
    # In production, you should hash passwords and verify with bcrypt
    if staff.password_hash != credentials.password:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Create JWT token with restaurant context
    token_data = {
        "sub": str(staff.id),
        "restaurant_id": staff.restaurant_id,
        "role": staff.role,
        "type": "restaurant_staff"
    }
    
    access_token = create_access_token(data=token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "staff": StaffResponse.model_validate(staff),
        "restaurant_id": staff.restaurant_id
    }


# SSE Endpoint for Real-time Notifications
@router.get("/notifications/stream")
async def stream_restaurant_notifications(
    token: str = Query(..., description="JWT token for authentication"),
    db: Session = Depends(get_db)
):
    """
    SSE endpoint for restaurant staff to receive real-time order notifications
    Stream continues indefinitely, pushing new orders within ~5 seconds
    """
    # Verify staff token
    try:
        payload = verify_token(token)
        staff_id = int(payload.get("sub"))
        restaurant_id = int(payload.get("restaurant_id"))
        token_type = payload.get("type")
        
        if token_type != "restaurant_staff":
            raise HTTPException(status_code=401, detail="Invalid token type")
            
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Verify staff exists and is active
    staff = db.query(RestaurantStaff).filter(
        RestaurantStaff.id == staff_id,
        RestaurantStaff.restaurant_id == restaurant_id,
        RestaurantStaff.is_active == True
    ).first()
    
    if not staff:
        raise HTTPException(status_code=404, detail="Staff member not found")

    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant or not restaurant.is_active:
        raise HTTPException(status_code=404, detail="Restaurant not found or inactive")

    async def event_generator():
        """Generate SSE events for restaurant order notifications"""
        
        # Send initial connection event
        yield {
            "event": "connected",
            "data": json.dumps({
                "message": f"Connected to {restaurant.name} notification stream",
                "restaurant_id": restaurant_id,
                "staff_name": staff.name,
                "connection_time": datetime.utcnow().isoformat()
            })
        }

        # Send current pending orders
        pending_orders = db.query(Order).filter(
            Order.restaurant_id == restaurant_id,
            Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PREPARING])
        ).order_by(Order.created_at.desc()).limit(10).all()

        if pending_orders:
            orders_data = []
            for order in pending_orders:
                user = db.query(User).filter(User.id == order.user_id).first()
                orders_data.append({
                    "id": order.id,
                    "customer_name": user.full_name if user else "Unknown",
                    "total_amount": order.total_amount,
                    "delivery_address": order.delivery_address,
                    "status": order.status.value,
                    "created_at": order.created_at.isoformat(),
                    "items_count": len(order.items)
                })

            yield {
                "event": "pending_orders",
                "data": json.dumps({
                    "orders": orders_data,
                    "count": len(orders_data),
                    "message": f"Current pending orders: {len(orders_data)}"
                })
            }

        # Send restaurant statistics
        stats = {
            "orders_today": 0,
            "revenue_today": 0.0,
            "pending_orders": len(pending_orders),
            "last_updated": datetime.utcnow().isoformat()
        }
        yield {
            "event": "stats",
            "data": json.dumps(stats)
        }

        # Subscribe to Redis pub/sub for real-time notifications
        pubsub = await subscribe_restaurant_notifications(restaurant_id)

        try:
            # Listen for new order notifications
            async for message in pubsub.listen():
                if message["type"] == "message":
                    try:
                        notification_data = json.loads(message["data"])
                        
                        # Forward notification to SSE client
                        yield {
                            "event": notification_data.get("event_type", "notification"),
                            "data": message["data"]
                        }
                        
                        # Send keep-alive ping every 30 seconds
                        await asyncio.sleep(0.1)
                        
                    except json.JSONDecodeError:
                        # Skip invalid JSON messages
                        continue
                        
        except asyncio.CancelledError:
            # Client disconnected
            await pubsub.unsubscribe()
            await pubsub.close()
        finally:
            await pubsub.unsubscribe()
            await pubsub.close()

    return EventSourceResponse(event_generator())


# Long Polling Fallback for Blocked Environments
@router.get("/notifications/poll")
async def poll_restaurant_notifications(
    token: str = Query(...),
    last_check: Optional[str] = Query(None, description="ISO timestamp of last check"),
    timeout: int = Query(30, description="Timeout in seconds", ge=5, le=60),
    db: Session = Depends(get_db)
):
    """
    Long polling fallback for environments that block SSE
    Request waits until new notification or timeout, then returns
    """
    # Verify staff token (same as SSE endpoint)
    try:
        payload = verify_token(token)
        staff_id = int(payload.get("sub"))
        restaurant_id = int(payload.get("restaurant_id"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    # Parse last check timestamp
    since_time = datetime.utcnow() - timedelta(minutes=5)  # Default: last 5 minutes
    if last_check:
        try:
            since_time = datetime.fromisoformat(last_check.replace('Z', '+00:00'))
        except ValueError:
            pass

    # Check for new notifications
    start_time = datetime.utcnow()
    while (datetime.utcnow() - start_time).seconds < timeout:
        
        # Check for new orders since last check
        new_orders = db.query(Order).filter(
            Order.restaurant_id == restaurant_id,
            Order.created_at > since_time,
            Order.status == OrderStatus.PENDING
        ).order_by(Order.created_at.desc()).all()

        if new_orders:
            # Return new notifications immediately
            notifications = []
            for order in new_orders:
                user = db.query(User).filter(User.id == order.user_id).first()
                notifications.append({
                    "event_type": "new_order",
                    "order_id": order.id,
                    "customer_name": user.full_name if user else "Unknown",
                    "total_amount": order.total_amount,
                    "delivery_address": order.delivery_address,
                    "status": order.status.value,
                    "created_at": order.created_at.isoformat(),
                    "message": f"New order #{order.id} - ${order.total_amount:.2f}"
                })

            return {
                "notifications": notifications,
                "count": len(notifications),
                "timestamp": datetime.utcnow().isoformat(),
                "next_poll_url": f"/restaurants/notifications/poll?last_check={datetime.utcnow().isoformat()}"
            }

        # Wait 2 seconds before checking again
        await asyncio.sleep(2)

    # Timeout reached, return empty result
    return {
        "notifications": [],
        "count": 0,
        "timestamp": datetime.utcnow().isoformat(),
        "next_poll_url": f"/restaurants/notifications/poll?last_check={datetime.utcnow().isoformat()}"
    }


# Acknowledge Notification
@router.post("/notifications/acknowledge")
async def acknowledge_notification(
    ack_data: NotificationAcknowledge,
    db: Session = Depends(get_db)
):
    """Mark a notification as acknowledged by staff member"""
    notification = db.query(OrderNotification).filter(
        OrderNotification.id == ack_data.notification_id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    # Update acknowledgment
    notification.is_acknowledged = True
    notification.acknowledged_by = ack_data.staff_id
    notification.acknowledged_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Notification acknowledged", "notification_id": ack_data.notification_id}


# Get Restaurant Dashboard Data
@router.get("/dashboard")
async def get_restaurant_dashboard(
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """Get complete dashboard data for restaurant"""
    try:
        payload = verify_token(token)
        restaurant_id = int(payload.get("restaurant_id"))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")

    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    # Get pending orders
    pending_orders = db.query(Order).filter(
        Order.restaurant_id == restaurant_id,
        Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED, OrderStatus.PREPARING])
    ).order_by(Order.created_at.desc()).all()

    orders_data = []
    for order in pending_orders:
        user = db.query(User).filter(User.id == order.user_id).first()
        orders_data.append({
            "id": order.id,
            "customer_name": user.full_name if user else "Unknown",
            "total_amount": order.total_amount,
            "delivery_address": order.delivery_address,
            "status": order.status.value,
            "created_at": order.created_at.isoformat(),
            "items_count": len(order.items)
        })

    # Get recent notifications
    recent_notifications = db.query(OrderNotification).filter(
        OrderNotification.restaurant_id == restaurant_id
    ).order_by(OrderNotification.created_at.desc()).limit(20).all()

    # Get statistics
    stats = {
        "orders_today": len([o for o in pending_orders if o.created_at.date() == datetime.utcnow().date()]),
        "revenue_today": sum(o.total_amount for o in pending_orders if o.created_at.date() == datetime.utcnow().date()),
        "pending_orders": len(pending_orders),
        "last_updated": datetime.utcnow().isoformat()
    }

    return {
        "restaurant": RestaurantResponse.model_validate(restaurant),
        "pending_orders": orders_data,
        "recent_notifications": [
            {
                "id": n.id,
                "order_id": n.order_id,
                "notification_type": n.notification_type,
                "is_acknowledged": n.is_acknowledged,
                "created_at": n.created_at.isoformat()
            } for n in recent_notifications
        ],
        "stats": stats
    }


# Simulate New Order (for testing)
@router.post("/simulate-order/{restaurant_id}")
async def simulate_new_order(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    """Simulate a new order notification for testing purposes"""
    restaurant = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    # Create sample order data
    sample_items = [
        {"name": "Margherita Pizza", "quantity": 2, "price": 12.99},
        {"name": "Caesar Salad", "quantity": 1, "price": 8.99}
    ]
    
    total_amount = sum(item["price"] * item["quantity"] for item in sample_items)
    
    # Publish notification
    await publish_new_order_notification(
        restaurant_id=restaurant_id,
        order_id=999,  # Fake order ID for testing
        customer_name="Test Customer",
        total_amount=total_amount,
        delivery_address="123 Test Street, Test City",
        items=sample_items,
        urgency="normal"
    )
    
    # In a real implementation, you would update restaurant statistics here
    # For now, we'll just log the simulated order
    print(f"Simulated order for restaurant {restaurant_id}: ${total_amount:.2f}")
    
    return {
        "message": "Test order notification sent",
        "restaurant_id": restaurant_id,
        "total_amount": total_amount
    }
