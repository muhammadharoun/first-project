"""
WebSocket Connection Manager for Feature 5: Customer Support Chat
Manages WebSocket connections, message broadcasting, and presence
"""

from fastapi import WebSocket
from typing import Dict, List, Set
import json
from datetime import datetime
import asyncio


class ConnectionManager:
    def __init__(self):
        # Active WebSocket connections: {user_id: [websockets]}
        self.active_connections: Dict[int, List[WebSocket]] = {}

        # Chat room subscriptions: {chat_room_id: {user_ids}}
        self.chat_subscriptions: Dict[int, Set[int]] = {}

        # Typing indicators: {chat_room_id: {user_id: timestamp}}
        self.typing_status: Dict[int, Dict[int, datetime]] = {}

    async def connect(self, websocket: WebSocket, user_id: int):
        """Connect a user's WebSocket"""
        await websocket.accept()

        if user_id not in self.active_connections:
            self.active_connections[user_id] = []

        self.active_connections[user_id].append(websocket)
        print(f"User {user_id} connected. Total connections: {len(self.active_connections[user_id])}")

    def disconnect(self, websocket: WebSocket, user_id: int):
        """Disconnect a user's WebSocket"""
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)

            # Remove user if no connections left
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
                print(f"User {user_id} fully disconnected")

    def subscribe_to_chat(self, chat_room_id: int, user_id: int):
        """Subscribe user to a chat room"""
        if chat_room_id not in self.chat_subscriptions:
            self.chat_subscriptions[chat_room_id] = set()

        self.chat_subscriptions[chat_room_id].add(user_id)
        print(f"User {user_id} subscribed to chat room {chat_room_id}")

    def unsubscribe_from_chat(self, chat_room_id: int, user_id: int):
        """Unsubscribe user from a chat room"""
        if chat_room_id in self.chat_subscriptions:
            self.chat_subscriptions[chat_room_id].discard(user_id)

            if not self.chat_subscriptions[chat_room_id]:
                del self.chat_subscriptions[chat_room_id]

    async def send_personal_message(self, message: dict, user_id: int):
        """Send message to a specific user (all their connections)"""
        if user_id in self.active_connections:
            disconnected = []

            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    print(f"Error sending to user {user_id}: {e}")
                    disconnected.append(connection)

            # Clean up disconnected connections
            for connection in disconnected:
                self.disconnect(connection, user_id)

    async def broadcast_to_chat(self, message: dict, chat_room_id: int, exclude_user_id: int = None):
        """Broadcast message to all users in a chat room"""
        if chat_room_id not in self.chat_subscriptions:
            print(f"[WS] No subscriptions for chat room {chat_room_id}")
            return

        subscribers = self.chat_subscriptions[chat_room_id]
        print(f"[WS] Broadcasting to chat room {chat_room_id}, subscribers: {subscribers}, exclude: {exclude_user_id}")

        for user_id in subscribers:
            # Skip excluded user (usually the sender)
            if exclude_user_id and user_id == exclude_user_id:
                continue

            print(f"[WS] Sending message to user {user_id}")
            await self.send_personal_message(message, user_id)

    async def broadcast_to_all_agents(self, message: dict):
        """Broadcast message to all connected agents (for new chat assignments)"""
        # This would require agent role tracking - simplified for now
        for user_id in self.active_connections.keys():
            await self.send_personal_message(message, user_id)

    def set_typing_status(self, chat_room_id: int, user_id: int, is_typing: bool):
        """Update user's typing status in a chat room"""
        if is_typing:
            if chat_room_id not in self.typing_status:
                self.typing_status[chat_room_id] = {}
            self.typing_status[chat_room_id][user_id] = datetime.utcnow()
        else:
            if chat_room_id in self.typing_status:
                self.typing_status[chat_room_id].pop(user_id, None)

    def get_typing_users(self, chat_room_id: int, exclude_user_id: int = None) -> List[int]:
        """Get list of users currently typing in a chat room"""
        if chat_room_id not in self.typing_status:
            return []

        # Clean up stale typing indicators (>10 seconds old)
        current_time = datetime.utcnow()
        stale_users = []

        for user_id, timestamp in self.typing_status[chat_room_id].items():
            if (current_time - timestamp).seconds > 10:
                stale_users.append(user_id)

        for user_id in stale_users:
            del self.typing_status[chat_room_id][user_id]

        # Return active typing users (excluding specified user)
        typing_users = list(self.typing_status[chat_room_id].keys())

        if exclude_user_id:
            typing_users = [uid for uid in typing_users if uid != exclude_user_id]

        return typing_users

    def get_online_users(self) -> List[int]:
        """Get list of all online user IDs"""
        return list(self.active_connections.keys())

    def is_user_online(self, user_id: int) -> bool:
        """Check if a user is online"""
        return user_id in self.active_connections


# Global connection manager instance
manager = ConnectionManager()
