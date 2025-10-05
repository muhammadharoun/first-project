"""
Feature 5: Customer Support Chat Schemas
Pydantic models for WebSocket chat messages
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime


# WebSocket Message Types
class WSMessageType:
    # Client -> Server
    MESSAGE = "message"
    TYPING_START = "typing_start"
    TYPING_STOP = "typing_stop"
    READ_RECEIPT = "read_receipt"

    # Server -> Client
    MESSAGE_RECEIVED = "message_received"
    MESSAGE_DELIVERED = "message_delivered"
    MESSAGE_READ = "message_read"
    TYPING_INDICATOR = "typing_indicator"
    PARTICIPANT_JOINED = "participant_joined"
    PARTICIPANT_LEFT = "participant_left"
    CHAT_ASSIGNED = "chat_assigned"
    CHAT_CLOSED = "chat_closed"
    ERROR = "error"


# Base WebSocket Message
class WSMessage(BaseModel):
    type: str
    data: dict
    timestamp: datetime = Field(default_factory=datetime.utcnow)


# Chat Room Schemas
class ChatRoomCreate(BaseModel):
    order_id: Optional[int] = None
    initial_message: Optional[str] = None


class ChatRoomResponse(BaseModel):
    id: int
    customer_id: int
    agent_id: Optional[int]
    order_id: Optional[int]
    status: str
    created_at: datetime
    closed_at: Optional[datetime]

    class Config:
        from_attributes = True


# Message Schemas
class MessageCreate(BaseModel):
    chat_room_id: int
    message: str


class MessageResponse(BaseModel):
    id: int
    chat_room_id: int
    sender_id: int
    message: str
    status: str
    is_system_message: bool
    created_at: datetime
    delivered_at: Optional[datetime]
    read_at: Optional[datetime]

    class Config:
        from_attributes = True


# WebSocket Event Data Schemas
class ChatMessageData(BaseModel):
    chat_room_id: int
    message: str


class TypingIndicatorData(BaseModel):
    chat_room_id: int
    user_id: int
    user_name: str
    is_typing: bool


class ReadReceiptData(BaseModel):
    chat_room_id: int
    message_id: int


class MessageDeliveryData(BaseModel):
    message_id: int
    chat_room_id: int
    sender_id: int
    sender_name: str
    message: str
    status: str
    created_at: datetime


class ParticipantEventData(BaseModel):
    chat_room_id: int
    user_id: int
    user_name: str
    role: str


class ChatAssignedData(BaseModel):
    chat_room_id: int
    agent_id: int
    agent_name: str


class ErrorData(BaseModel):
    error: str
    details: Optional[str] = None


# Agent Dashboard Schemas
class ActiveChatSummary(BaseModel):
    id: int
    customer_id: int
    customer_name: str
    order_id: Optional[int]
    last_message: Optional[str]
    last_message_time: Optional[datetime]
    unread_count: int
    status: str

    class Config:
        from_attributes = True
