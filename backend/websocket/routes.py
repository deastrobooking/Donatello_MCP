"""
WebSocket routes for real-time updates
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from backend.websocket.manager import manager
from backend.database.connection import get_db
from backend.auth.security import decode_access_token
from backend.models.user import User

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time updates"""
    # Validate token BEFORE accepting connection
    try:
        payload = decode_access_token(token)
        user_id_str = payload.get("sub")
        
        if not user_id_str:
            await websocket.close(code=1008, reason="Invalid token")
            return
        
        # Convert string user_id to int
        try:
            user_id = int(user_id_str)
        except ValueError:
            await websocket.close(code=1008, reason="Invalid user ID")
            return
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.is_active:
            await websocket.close(code=1008, reason="User not found or inactive")
            return
    except Exception as e:
        # Authentication failed - reject connection
        print(f"WebSocket auth failed: {e}")
        await websocket.close(code=1008, reason="Authentication failed")
        return
    
    # Only accept connection after successful authentication
    try:
        # Accept connection
        await manager.connect(websocket, user_id)
        
        try:
            while True:
                # Receive messages from client
                data = await websocket.receive_json()
                
                # Handle different message types
                if data.get("type") == "subscribe":
                    # Subscribe to a room (dataset or job updates)
                    room = data.get("room")
                    if room:
                        manager.join_room(room, user_id)
                        await manager.send_personal_message(
                            {"type": "subscribed", "room": room},
                            user_id
                        )
                
                elif data.get("type") == "unsubscribe":
                    # Unsubscribe from a room
                    room = data.get("room")
                    if room:
                        manager.leave_room(room, user_id)
                        await manager.send_personal_message(
                            {"type": "unsubscribed", "room": room},
                            user_id
                        )
                
                elif data.get("type") == "ping":
                    # Respond to ping for connection health check
                    await manager.send_personal_message(
                        {"type": "pong"},
                        user_id
                    )
        
        except WebSocketDisconnect:
            manager.disconnect(websocket, user_id)
    
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.close(code=1011)
