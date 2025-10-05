"""
Feature 4: Order Notification Hooks
Automatic notification triggers when orders are created or updated
"""

from sqlalchemy.orm import Session
from sqlalchemy import event
from models.order import Order, OrderStatus
from models.user import User
from models.restaurant import Restaurant, OrderNotification
from redis_client import (
    publish_new_order_notification, publish_order_status_change,
    publish_order_cancelled, update_restaurant_stats
)
import asyncio
from datetime import datetime


async def handle_new_order_created(order: Order, db: Session):
    """
    Handle new order creation - send notification to restaurant
    This is called automatically when a new order is created
    """
    try:
        # Get order details
        user = db.query(User).filter(User.id == order.user_id).first()
        restaurant = db.query(Restaurant).filter(Restaurant.id == order.restaurant_id).first()
        
        if not user or not restaurant:
            return
        
        # Prepare order items data
        items_data = []
        for item in order.items:
            items_data.append({
                "name": item.menu_item.name if item.menu_item else "Unknown Item",
                "quantity": item.quantity,
                "price": item.price
            })
        
        # Determine urgency based on order value and time
        urgency = "normal"
        if order.total_amount > 50:
            urgency = "high"
        elif order.total_amount > 100:
            urgency = "urgent"
        
        # Send notification to restaurant dashboard
        await publish_new_order_notification(
            restaurant_id=order.restaurant_id,
            order_id=order.id,
            customer_name=user.full_name,
            total_amount=order.total_amount,
            delivery_address=order.delivery_address,
            items=items_data,
            urgency=urgency
        )
        
        # Create notification record
        notification = OrderNotification(
            order_id=order.id,
            restaurant_id=order.restaurant_id,
            notification_type="new_order",
            is_acknowledged=False
        )
        db.add(notification)
        db.commit()
        
        # Update restaurant statistics
        await update_restaurant_stats(order.restaurant_id, {
            "orders_today": 1,
            "revenue_today": order.total_amount,
            "pending_orders": 1
        })
        
        print(f"✅ New order notification sent: Order #{order.id} to Restaurant #{order.restaurant_id}")
        
    except Exception as e:
        print(f"❌ Error sending new order notification: {e}")


async def handle_order_status_change(order: Order, old_status: str, new_status: str, db: Session):
    """
    Handle order status changes - notify restaurant of updates
    """
    try:
        user = db.query(User).filter(User.id == order.user_id).first()
        if not user:
            return
        
        # Send status change notification
        await publish_order_status_change(
            restaurant_id=order.restaurant_id,
            order_id=order.id,
            old_status=old_status,
            new_status=new_status,
            customer_name=user.full_name
        )
        
        # Create notification record
        notification = OrderNotification(
            order_id=order.id,
            restaurant_id=order.restaurant_id,
            notification_type="status_change",
            is_acknowledged=False
        )
        db.add(notification)
        db.commit()
        
        # Update stats based on status change
        stats_update = {}
        if new_status == OrderStatus.DELIVERED.value:
            stats_update["pending_orders"] = -1  # Decrease pending count
        elif old_status == OrderStatus.PENDING.value and new_status == OrderStatus.CONFIRMED.value:
            # Order confirmed, no change to pending count but could update other metrics
            pass
        
        if stats_update:
            await update_restaurant_stats(order.restaurant_id, stats_update)
        
        print(f"✅ Status change notification sent: Order #{order.id} {old_status} → {new_status}")
        
    except Exception as e:
        print(f"❌ Error sending status change notification: {e}")


async def handle_order_cancelled(order: Order, reason: str, db: Session):
    """
    Handle order cancellation - notify restaurant
    """
    try:
        user = db.query(User).filter(User.id == order.user_id).first()
        if not user:
            return
        
        # Send cancellation notification
        await publish_order_cancelled(
            restaurant_id=order.restaurant_id,
            order_id=order.id,
            customer_name=user.full_name,
            reason=reason
        )
        
        # Create notification record
        notification = OrderNotification(
            order_id=order.id,
            restaurant_id=order.restaurant_id,
            notification_type="order_cancelled",
            is_acknowledged=False
        )
        db.add(notification)
        db.commit()
        
        # Update stats - decrease pending orders and revenue
        await update_restaurant_stats(order.restaurant_id, {
            "pending_orders": -1,
            "revenue_today": -order.total_amount
        })
        
        print(f"✅ Cancellation notification sent: Order #{order.id}")
        
    except Exception as e:
        print(f"❌ Error sending cancellation notification: {e}")


def setup_order_event_listeners():
    """
    Set up SQLAlchemy event listeners for automatic notifications
    Call this during application startup
    """
    
    @event.listens_for(Order, 'after_insert')
    def receive_after_insert(mapper, connection, target):
        """Trigger notification when new order is created"""
        # This runs in sync context, so we need to handle async carefully
        # In production, you might want to use a task queue like Celery
        try:
            # Get a new database session for the hook
            from database import SessionLocal
            db = SessionLocal()
            
            # Run the async notification handler
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(handle_new_order_created(target, db))
            loop.close()
            
            db.close()
        except Exception as e:
            print(f"Error in order insert hook: {e}")
    
    @event.listens_for(Order.status, 'set')
    def receive_status_change(target, value, oldvalue, initiator):
        """Trigger notification when order status changes"""
        if oldvalue != value and oldvalue is not None:
            try:
                from database import SessionLocal
                db = SessionLocal()
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(
                    handle_order_status_change(target, oldvalue.value, value.value, db)
                )
                loop.close()
                
                db.close()
            except Exception as e:
                print(f"Error in order status change hook: {e}")


# Manual notification functions for use in API endpoints
async def notify_new_order(order_id: int, db: Session):
    """Manually trigger new order notification"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if order:
        await handle_new_order_created(order, db)


async def notify_status_change(order_id: int, old_status: str, new_status: str, db: Session):
    """Manually trigger status change notification"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if order:
        await handle_order_status_change(order, old_status, new_status, db)


async def notify_order_cancelled(order_id: int, reason: str, db: Session):
    """Manually trigger cancellation notification"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if order:
        await handle_order_cancelled(order, reason, db)
