from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import socketio
import uvicorn

from app.core.config import settings
from app.core.database import engine, create_tables
from app.api.auth import router as auth_router
from app.api.schools import router as schools_router
from app.api.buses import router as buses_router
from app.api.routes import router as routes_router
from app.api.attendants import router as attendants_router
from app.api.parents import router as parents_router
from app.api.students import router as students_router
from app.api.attendance import router as attendance_router
from app.api.notifications import router as notifications_router
from app.api.branding import router as branding_router
from app.api.subscriptions import router as subscriptions_router
from app.websocket.manager import ConnectionManager

# Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins="*"
)
socket_app = socketio.ASGIApp(sio)

# WebSocket connection manager
manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await create_tables()
    yield
    # Shutdown
    pass

app = FastAPI(
    title="School Bus Tracking API",
    description="A comprehensive SaaS platform for school bus tracking and management",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for uploads
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# Mount Socket.IO
app.mount("/socket.io", socket_app)

# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(schools_router, prefix="/api/schools", tags=["Schools"])
app.include_router(buses_router, prefix="/api/buses", tags=["Buses"])
app.include_router(routes_router, prefix="/api/routes", tags=["Routes"])
app.include_router(attendants_router, prefix="/api/attendants", tags=["Attendants"])
app.include_router(parents_router, prefix="/api/parents", tags=["Parents"])
app.include_router(students_router, prefix="/api/students", tags=["Students"])
app.include_router(attendance_router, prefix="/api/attendance", tags=["Attendance"])
app.include_router(notifications_router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(branding_router, prefix="/api/branding", tags=["Branding"])
app.include_router(subscriptions_router, prefix="/api/subscriptions", tags=["Subscriptions"])

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"User {user_id}: {data}")
    except:
        manager.disconnect(websocket, user_id)

# Socket.IO events
@sio.event
async def connect(sid, environ):
    print(f"Client {sid} connected")

@sio.event
async def disconnect(sid):
    print(f"Client {sid} disconnected")

@sio.event
async def location_update(sid, data):
    # Broadcast location updates to relevant users
    await sio.emit('bus_location', data, room=data.get('school_id'))

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)