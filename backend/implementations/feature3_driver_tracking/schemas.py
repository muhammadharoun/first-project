"""
Feature 3: Driver Location Tracking Schemas
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# Driver Schemas
class DriverCreate(BaseModel):
    name: str
    phone: str
    vehicle_type: str


class DriverResponse(BaseModel):
    id: int
    name: str
    phone: str
    vehicle_type: Optional[str]
    is_available: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Driver Location Schemas
class DriverLocationUpdate(BaseModel):
    """Driver posts this every 10-15 seconds"""
    driver_id: int
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    order_id: Optional[int] = None  # If driver is on delivery


class DriverLocationResponse(BaseModel):
    id: int
    driver_id: int
    latitude: float
    longitude: float
    timestamp: datetime

    class Config:
        from_attributes = True


# SSE Event Schema
class DriverLocationEvent(BaseModel):
    """Sent via SSE to customers tracking their delivery"""
    order_id: int
    driver_id: int
    driver_name: str
    latitude: float
    longitude: float
    timestamp: datetime
    message: str
