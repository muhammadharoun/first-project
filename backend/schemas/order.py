from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from models.order import OrderStatus


# OrderItem Schemas
class OrderItemCreate(BaseModel):
    menu_item_id: int
    quantity: int = Field(gt=0)


class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    menu_item_id: int
    quantity: int
    price: float

    class Config:
        from_attributes = True


# Order Schemas
class OrderCreate(BaseModel):
    restaurant_id: int
    delivery_address: str
    items: List[OrderItemCreate]


class OrderUpdate(BaseModel):
    status: OrderStatus


class OrderResponse(BaseModel):
    id: int
    user_id: int
    restaurant_id: int
    driver_id: Optional[int]
    status: OrderStatus
    total_amount: float
    delivery_address: str
    created_at: datetime
    updated_at: Optional[datetime]
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True


# SSE Event Schema
class OrderStatusEvent(BaseModel):
    order_id: int
    status: OrderStatus
    timestamp: datetime
    message: str
