"""
WebSocket connection manager and event emission for real-time updates.
"""
import asyncio
from datetime import datetime

from fastapi import WebSocket

_main_loop = None


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for conn in self.active_connections:
            try:
                await conn.send_json(message)
            except Exception:
                pass


ws_manager = ConnectionManager()


def set_event_loop(loop: asyncio.AbstractEventLoop):
    global _main_loop
    _main_loop = loop


def emit_event(event_type: str, data: dict):
    """Emit event to WebSocket clients (non-blocking)."""
    payload = {
        "type": event_type,
        "data": data,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    if _main_loop:
        asyncio.run_coroutine_threadsafe(ws_manager.broadcast(payload), _main_loop)
