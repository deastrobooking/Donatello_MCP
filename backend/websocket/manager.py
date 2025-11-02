"""
WebSocket connection manager for real-time updates
"""
from typing import Dict, List
from fastapi import WebSocket
import json


class ConnectionManager:
    """Manages WebSocket connections for real-time updates"""
    
    def __init__(self):
        # Active connections: user_id -> list of websockets
        self.active_connections: Dict[int, List[WebSocket]] = {}
        # Room subscriptions: room_name -> list of user_ids
        self.rooms: Dict[str, List[int]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, user_id: int):
        """Remove a WebSocket connection"""
        if user_id in self.active_connections:
            self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]
        
        # Remove from all rooms
        for room_name, members in self.rooms.items():
            if user_id in members:
                members.remove(user_id)
    
    async def send_personal_message(self, message: dict, user_id: int):
        """Send a message to a specific user"""
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_json(message)
    
    async def broadcast(self, message: dict):
        """Send a message to all connected clients"""
        for connections in self.active_connections.values():
            for connection in connections:
                await connection.send_json(message)
    
    async def broadcast_to_room(self, room: str, message: dict):
        """Send a message to all users in a room"""
        if room in self.rooms:
            for user_id in self.rooms[room]:
                await self.send_personal_message(message, user_id)
    
    def join_room(self, room: str, user_id: int):
        """Add a user to a room"""
        if room not in self.rooms:
            self.rooms[room] = []
        if user_id not in self.rooms[room]:
            self.rooms[room].append(user_id)
    
    def leave_room(self, room: str, user_id: int):
        """Remove a user from a room"""
        if room in self.rooms and user_id in self.rooms[room]:
            self.rooms[room].remove(user_id)
    
    async def send_job_progress(self, job_id: int, progress: int, status: str, message: str = ""):
        """Send job progress update to all subscribers"""
        await self.broadcast_to_room(
            f"job_{job_id}",
            {
                "type": "job_progress",
                "job_id": job_id,
                "progress": progress,
                "status": status,
                "message": message
            }
        )
    
    async def send_dataset_update(self, dataset_id: int, event: str, data: dict):
        """Send dataset update to all subscribers"""
        await self.broadcast_to_room(
            f"dataset_{dataset_id}",
            {
                "type": "dataset_update",
                "dataset_id": dataset_id,
                "event": event,
                "data": data
            }
        )


# Global connection manager instance
manager = ConnectionManager()
