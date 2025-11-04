from typing import List, Dict
from fastapi import WebSocket
import json

class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}
        self.school_connections: Dict[int, List[int]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: int, school_id: int = None):
        await websocket.accept()
        self.active_connections[user_id] = websocket
        
        if school_id:
            if school_id not in self.school_connections:
                self.school_connections[school_id] = []
            self.school_connections[school_id].append(user_id)
    
    def disconnect(self, user_id: int, school_id: int = None):
        if user_id in self.active_connections:
            del self.active_connections[user_id]
        
        if school_id and school_id in self.school_connections:
            if user_id in self.school_connections[school_id]:
                self.school_connections[school_id].remove(user_id)
    
    async def send_personal_message(self, message: str, user_id: int):
        if user_id in self.active_connections:
            websocket = self.active_connections[user_id]
            await websocket.send_text(message)
    
    async def send_to_school(self, message: str, school_id: int):
        if school_id in self.school_connections:
            for user_id in self.school_connections[school_id]:
                await self.send_personal_message(message, user_id)
    
    async def broadcast_bus_location(self, bus_data: dict, school_id: int):
        message = json.dumps({
            "type": "bus_location_update",
            "data": bus_data
        })
        await self.send_to_school(message, school_id)
    
    async def broadcast_attendance_update(self, attendance_data: dict, school_id: int):
        message = json.dumps({
            "type": "attendance_update",
            "data": attendance_data
        })
        await self.send_to_school(message, school_id)
    
    async def send_notification(self, notification_data: dict, user_id: int = None, school_id: int = None):
        message = json.dumps({
            "type": "notification",
            "data": notification_data
        })
        
        if user_id:
            await self.send_personal_message(message, user_id)
        elif school_id:
            await self.send_to_school(message, school_id)