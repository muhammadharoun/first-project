"""
Restaurant Order Notifications Schemas
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# Restaurant Schemas
class RestaurantResponse(BaseModel):
    id: int
    name: str
    address: str
    phone: Optional[str]
    cuisine_type: Optional[str]
    rating: float
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class MenuItemResponse(BaseModel):
    id: int
    restaurant_id: int
    name: str
    description: Optional[str]
    price: float
    is_available: bool

    class Config:
        from_attributes = True


# Staff Authentication Schemas
class StaffRegister(BaseModel):
    restaurant_id: int
    name: str
    email: str
    password: str
    role: str = "staff"  # staff, manager, admin


class StaffLogin(BaseModel):
    email: str
    password: str


class StaffResponse(BaseModel):
    id: int
    restaurant_id: int
    name: str
    email: str
    role: str
    is_active: bool

    class Config:
        from_attributes = True


# Order Notification Schemas
class OrderNotificationEvent(BaseModel):
    """SSE event sent to restaurant dashboard"""
    event_type: str  # new_order, status_change, order_cancelled
    order_id: int
    restaurant_id: int
    customer_name: str
    total_amount: float
    delivery_address: str
    items: List[dict]
    status: str
    created_at: datetime
    message: str
    urgency: str = "normal"  # normal, high, urgent


class OrderNotificationResponse(BaseModel):
    id: int
    order_id: int
    restaurant_id: int
    notification_type: str
    is_acknowledged: bool
    acknowledged_by: Optional[int]
    acknowledged_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationAcknowledge(BaseModel):
    """Request to acknowledge a notification"""
    notification_id: int
    staff_id: int


# Dashboard Data Schemas
class RestaurantDashboardData(BaseModel):
    """Complete dashboard data for restaurant"""
    restaurant: RestaurantResponse
    pending_orders: List[dict]
    recent_notifications: List[OrderNotificationResponse]
    stats: dict


class OrderSummary(BaseModel):
    """Simplified order data for notifications"""
    id: int
    customer_name: str
    total_amount: float
    delivery_address: str
    status: str
    items_count: int
    created_at: datetime
    estimated_prep_time: Optional[int] = None  # minutes
