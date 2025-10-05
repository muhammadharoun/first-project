"""
Feature 5: Customer Support Chat Router
WebSocket-based real-time chat with typing indicators and read receipts
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import json

from database import get_db
from auth import get_current_user, verify_token
from models.user import User
from models.chat import ChatRoom, ChatMessage, ChatParticipant, ChatRoomStatus, MessageStatus, ParticipantRole
from schemas.chat import (
    ChatRoomCreate, ChatRoomResponse, MessageResponse,
    WSMessageType, ChatMessageData, TypingIndicatorData,
    ReadReceiptData, MessageDeliveryData, ParticipantEventData,
    ChatAssignedData, ActiveChatSummary
)
from ws_manager import manager

router = APIRouter(prefix="/chat", tags=["chat"])


# REST Endpoints
@router.post("/rooms", response_model=ChatRoomResponse)
async def create_chat_room(
    chat_data: ChatRoomCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new chat room (customer initiates support)"""

    # Create chat room
    chat_room = ChatRoom(
        customer_id=current_user.id,
        order_id=chat_data.order_id,
        status=ChatRoomStatus.WAITING
    )
    db.add(chat_room)
    db.flush()

    # Add customer as participant
    customer_participant = ChatParticipant(
        chat_room_id=chat_room.id,
        user_id=current_user.id,
        role=ParticipantRole.CUSTOMER
    )
    db.add(customer_participant)

    # Add initial message if provided
    if chat_data.initial_message:
        initial_msg = ChatMessage(
            chat_room_id=chat_room.id,
            sender_id=current_user.id,
            message=chat_data.initial_message,
            status=MessageStatus.SENT
        )
        db.add(initial_msg)

    # Add system message
    system_msg = ChatMessage(
        chat_room_id=chat_room.id,
        sender_id=current_user.id,
        message=f"Chat started by {current_user.full_name or current_user.email}",
        is_system_message=True
    )
    db.add(system_msg)

    db.commit()
    db.refresh(chat_room)

    # Notify all agents about new chat (simplified - in production, route to available agents)
    await manager.broadcast_to_all_agents({
        "type": "new_chat_waiting",
        "data": {
            "chat_room_id": chat_room.id,
            "customer_id": current_user.id,
            "customer_name": current_user.full_name or current_user.email,
            "order_id": chat_data.order_id
        }
    })

    return ChatRoomResponse.model_validate(chat_room)


@router.get("/rooms", response_model=List[ChatRoomResponse])
async def get_user_chat_rooms(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all chat rooms for current user (includes waiting chats for agents to see)"""
    # Get user's own chats (as customer or agent)
    own_chats = db.query(ChatRoom).filter(
        (ChatRoom.customer_id == current_user.id) | (ChatRoom.agent_id == current_user.id)
    )

    # Also get all waiting chats (so agents can see and claim them)
    waiting_chats = db.query(ChatRoom).filter(
        ChatRoom.status == ChatRoomStatus.WAITING,
        ChatRoom.customer_id != current_user.id  # Don't duplicate own chats
    )

    # Combine both queries
    all_rooms = own_chats.union(waiting_chats).order_by(ChatRoom.created_at.desc()).all()

    return [ChatRoomResponse.model_validate(room) for room in all_rooms]


@router.get("/rooms/{chat_room_id}/messages", response_model=List[MessageResponse])
async def get_chat_messages(
    chat_room_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all messages in a chat room"""
    # Verify user is participant
    chat_room = db.query(ChatRoom).filter(ChatRoom.id == chat_room_id).first()
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")

    if chat_room.customer_id != current_user.id and chat_room.agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this chat")

    messages = db.query(ChatMessage).filter(
        ChatMessage.chat_room_id == chat_room_id
    ).order_by(ChatMessage.created_at.asc()).all()

    return [MessageResponse.model_validate(msg) for msg in messages]


@router.post("/rooms/{chat_room_id}/assign")
async def assign_chat_to_agent(
    chat_room_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Assign chat room to an agent (agent claims it)"""
    chat_room = db.query(ChatRoom).filter(ChatRoom.id == chat_room_id).first()
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")

    if chat_room.status != ChatRoomStatus.WAITING:
        raise HTTPException(status_code=400, detail="Chat already assigned or closed")

    # Assign to current user (agent)
    chat_room.agent_id = current_user.id
    chat_room.status = ChatRoomStatus.ACTIVE

    # Add agent as participant
    agent_participant = ChatParticipant(
        chat_room_id=chat_room.id,
        user_id=current_user.id,
        role=ParticipantRole.AGENT
    )
    db.add(agent_participant)

    # Add system message
    system_msg = ChatMessage(
        chat_room_id=chat_room.id,
        sender_id=current_user.id,
        message=f"Agent {current_user.full_name or current_user.email} joined the chat",
        is_system_message=True
    )
    db.add(system_msg)

    db.commit()

    # Notify customer
    await manager.broadcast_to_chat({
        "type": WSMessageType.CHAT_ASSIGNED,
        "data": ChatAssignedData(
            chat_room_id=chat_room.id,
            agent_id=current_user.id,
            agent_name=current_user.full_name or current_user.email
        ).dict()
    }, chat_room.id)

    return {"message": "Chat assigned successfully", "chat_room_id": chat_room.id}


@router.post("/rooms/{chat_room_id}/close")
async def close_chat_room(
    chat_room_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Close a chat room"""
    chat_room = db.query(ChatRoom).filter(ChatRoom.id == chat_room_id).first()
    if not chat_room:
        raise HTTPException(status_code=404, detail="Chat room not found")

    if chat_room.customer_id != current_user.id and chat_room.agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    chat_room.status = ChatRoomStatus.CLOSED
    chat_room.closed_at = datetime.utcnow()

    # Add system message
    system_msg = ChatMessage(
        chat_room_id=chat_room.id,
        sender_id=current_user.id,
        message=f"Chat closed by {current_user.full_name or current_user.email}",
        is_system_message=True
    )
    db.add(system_msg)

    db.commit()

    # Notify all participants
    await manager.broadcast_to_chat({
        "type": WSMessageType.CHAT_CLOSED,
        "data": {"chat_room_id": chat_room.id}
    }, chat_room.id)

    return {"message": "Chat closed successfully"}


# WebSocket Endpoint
@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time chat"""

    # Verify token
    try:
        payload = verify_token(token)
        user_id = int(payload.get("sub"))
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return

    # Get user
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        await websocket.close(code=4002, reason="User not found")
        return

    # Connect user
    await manager.connect(websocket, user_id)

    try:
        # Send connection confirmation
        await websocket.send_json({
            "type": "connected",
            "data": {
                "user_id": user_id,
                "user_name": user.full_name or user.email,
                "message": "Connected to chat server"
            }
        })

        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get("type")
            message_data = data.get("data", {})

            print(f"[WS] Received from user {user_id}: type='{message_type}', data={message_data}")

            if message_type == WSMessageType.MESSAGE:
                print(f"[WS] Message type matched! Calling handle_chat_message")
                # Handle chat message
                await handle_chat_message(user, message_data, db)
            elif message_type == "message":  # Fallback for lowercase
                print(f"[WS] Message type matched (lowercase)! Calling handle_chat_message")
                await handle_chat_message(user, message_data, db)

            elif message_type == WSMessageType.TYPING_START:
                # Handle typing indicator start
                await handle_typing_indicator(user, message_data, is_typing=True, db=db)

            elif message_type == WSMessageType.TYPING_STOP:
                # Handle typing indicator stop
                await handle_typing_indicator(user, message_data, is_typing=False, db=db)

            elif message_type == WSMessageType.READ_RECEIPT:
                # Handle read receipt
                await handle_read_receipt(user, message_data, db)

            elif message_type == "subscribe":
                # Subscribe to chat room
                chat_room_id = message_data.get("chat_room_id")
                if chat_room_id:
                    manager.subscribe_to_chat(chat_room_id, user_id)
                    # Send subscription confirmation
                    await websocket.send_json({
                        "type": "subscribed",
                        "data": {
                            "chat_room_id": chat_room_id,
                            "user_id": user_id,
                            "message": f"Subscribed to chat room {chat_room_id}"
                        }
                    })

            elif message_type == "unsubscribe":
                # Unsubscribe from chat room
                chat_room_id = message_data.get("chat_room_id")
                if chat_room_id:
                    manager.unsubscribe_from_chat(chat_room_id, user_id)

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        print(f"User {user_id} disconnected")
    except Exception as e:
        print(f"WebSocket error for user {user_id}: {e}")
        manager.disconnect(websocket, user_id)


async def handle_chat_message(user: User, data: dict, db: Session):
    """Handle incoming chat message"""
    chat_room_id = data.get("chat_room_id")
    message_text = data.get("message")

    print(f"[CHAT] User {user.id} sending message to room {chat_room_id}: {message_text}")

    if not chat_room_id or not message_text:
        return

    # Save message to database
    new_message = ChatMessage(
        chat_room_id=chat_room_id,
        sender_id=user.id,
        message=message_text,
        status=MessageStatus.SENT
    )
    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    print(f"[CHAT] Message saved to DB with ID {new_message.id}")

    # Broadcast to chat room participants
    message_payload = {
        "type": WSMessageType.MESSAGE_RECEIVED,
        "data": MessageDeliveryData(
            message_id=new_message.id,
            chat_room_id=chat_room_id,
            sender_id=user.id,
            sender_name=user.full_name or user.email,
            message=message_text,
            status=MessageStatus.SENT.value,
            created_at=new_message.created_at
        ).dict()
    }

    print(f"[CHAT] Broadcasting message to room {chat_room_id}")
    await manager.broadcast_to_chat(message_payload, chat_room_id)

    # Stop typing indicator for sender
    manager.set_typing_status(chat_room_id, user.id, False)


async def handle_typing_indicator(user: User, data: dict, is_typing: bool, db: Session):
    """Handle typing indicator"""
    chat_room_id = data.get("chat_room_id")
    if not chat_room_id:
        return

    # Update typing status
    manager.set_typing_status(chat_room_id, user.id, is_typing)

    # Broadcast typing indicator to other participants
    await manager.broadcast_to_chat({
        "type": WSMessageType.TYPING_INDICATOR,
        "data": TypingIndicatorData(
            chat_room_id=chat_room_id,
            user_id=user.id,
            user_name=user.full_name or user.email,
            is_typing=is_typing
        ).dict()
    }, chat_room_id, exclude_user_id=user.id)


async def handle_read_receipt(user: User, data: dict, db: Session):
    """Handle read receipt"""
    message_id = data.get("message_id")
    chat_room_id = data.get("chat_room_id")

    if not message_id or not chat_room_id:
        return

    # Update message status
    message = db.query(ChatMessage).filter(ChatMessage.id == message_id).first()
    if message and message.sender_id != user.id:
        message.status = MessageStatus.READ
        message.read_at = datetime.utcnow()
        db.commit()

        # Notify sender
        await manager.send_personal_message({
            "type": WSMessageType.MESSAGE_READ,
            "data": {
                "message_id": message_id,
                "chat_room_id": chat_room_id,
                "read_by": user.id,
                "read_at": message.read_at.isoformat()
            }
        }, message.sender_id)
