from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sse_starlette.sse import EventSourceResponse
from typing import List
import asyncio
import json
from datetime import datetime

from database import get_db
from auth import get_current_user
from models.user import User
from models.order import Order, OrderItem, OrderStatus
from models.restaurant import Restaurant, MenuItem
from schemas.order import OrderCreate, OrderResponse, OrderUpdate, OrderStatusEvent
from redis_client import publish_order_update, subscribe_order_updates, publish_new_order_notification

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new order"""
    # Verify restaurant exists
    restaurant = db.query(Restaurant).filter(Restaurant.id == order_data.restaurant_id).first()
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    # Calculate total amount
    total_amount = 0
    order_items_data = []

    for item in order_data.items:
        menu_item = db.query(MenuItem).filter(MenuItem.id == item.menu_item_id).first()
        if not menu_item:
            raise HTTPException(status_code=404, detail=f"Menu item {item.menu_item_id} not found")

        item_total = menu_item.price * item.quantity
        total_amount += item_total
        order_items_data.append({
            "menu_item_id": item.menu_item_id,
            "quantity": item.quantity,
            "price": menu_item.price
        })

    # Create order
    new_order = Order(
        user_id=current_user.id,
        restaurant_id=order_data.restaurant_id,
        delivery_address=order_data.delivery_address,
        total_amount=total_amount,
        status=OrderStatus.PENDING
    )
    db.add(new_order)
    db.flush()  # Get order ID

    # Create order items
    for item_data in order_items_data:
        order_item = OrderItem(
            order_id=new_order.id,
            **item_data
        )
        db.add(order_item)

    db.commit()
    db.refresh(new_order)

    # Publish initial order event (for customer order tracking)
    await publish_order_update(
        new_order.id,
        OrderStatus.PENDING.value,
        "Order created successfully"
    )

    # Publish restaurant notification (Feature 4)
    # Prepare items list for notification
    items_for_notification = []
    for item_data in order_items_data:
        menu_item = db.query(MenuItem).filter(MenuItem.id == item_data["menu_item_id"]).first()
        if menu_item:
            items_for_notification.append({
                "name": menu_item.name,
                "quantity": item_data["quantity"],
                "price": item_data["price"]
            })

    # Send notification to restaurant
    await publish_new_order_notification(
        restaurant_id=new_order.restaurant_id,
        order_id=new_order.id,
        customer_name=current_user.full_name or current_user.email,
        total_amount=total_amount,
        delivery_address=order_data.delivery_address,
        items=items_for_notification,
        urgency="normal"
    )

    return OrderResponse.model_validate(new_order)


@router.get("", response_model=List[OrderResponse])
async def get_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all orders for current user"""
    orders = db.query(Order).filter(Order.user_id == current_user.id).all()
    return [OrderResponse.model_validate(order) for order in orders]


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific order"""
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    return OrderResponse.model_validate(order)


@router.put("/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    order_update: OrderUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update order status (for testing - in production this would be restricted to admin/driver)"""
    order = db.query(Order).filter(Order.id == order_id).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    old_status = order.status
    order.status = order_update.status
    db.commit()
    db.refresh(order)

    # Publish status update
    status_messages = {
        OrderStatus.CONFIRMED: "Order confirmed by restaurant",
        OrderStatus.PREPARING: "Restaurant is preparing your order",
        OrderStatus.READY: "Order is ready for pickup",
        OrderStatus.PICKED_UP: "Driver has picked up your order",
        OrderStatus.DELIVERING: "Order is on the way",
        OrderStatus.DELIVERED: "Order delivered successfully",
        OrderStatus.CANCELLED: "Order has been cancelled"
    }

    await publish_order_update(
        order.id,
        order.status.value,
        status_messages.get(order.status, f"Order status updated to {order.status.value}")
    )

    return OrderResponse.model_validate(order)


@router.get("/{order_id}/stream")
async def stream_order_updates(
    order_id: int,
    token: str,
    db: Session = Depends(get_db)
):
    """SSE endpoint for real-time order status updates"""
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

    async def event_generator():
        """Generate SSE events for order updates"""
        # Send initial connection event
        yield {
            "event": "connected",
            "data": json.dumps({
                "message": "Connected to order updates",
                "order_id": order_id
            })
        }

        # Send current order status immediately
        yield {
            "event": "status",
            "data": json.dumps({
                "order_id": order_id,
                "status": order.status.value,
                "timestamp": datetime.utcnow().isoformat(),
                "message": f"Current status: {order.status.value}"
            })
        }

        # Subscribe to Redis pub/sub
        pubsub = await subscribe_order_updates(order_id)

        try:
            # Listen for updates
            async for message in pubsub.listen():
                if message["type"] == "message":
                    # Forward the update to SSE client
                    yield {
                        "event": "status",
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
