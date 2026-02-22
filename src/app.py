"""
FastAPI application - Cursor Task Tracker (MCP + REST API + WebSocket).
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src import database as db
from src.config import DASHBOARD_DIST
from src.mcp_plugin import mcp, on_startup
from src.routes import api, register_static_and_spa
from src.websocket import set_event_loop


@asynccontextmanager
async def app_lifespan(app: FastAPI):
    set_event_loop(asyncio.get_running_loop())
    db.init_db()
    on_startup()
    yield


mcp_app = mcp.http_app(path="/")


def _combine_lifespans(first, second):
    """Run two lifespan context managers in order (for FastAPI + MCP)."""
    @asynccontextmanager
    async def combined(app):
        async with first(app):
            async with second(app):
                yield
    return combined


try:
    from fastmcp.utilities.lifespan import combine_lifespans
except ImportError:
    combine_lifespans = _combine_lifespans

app = FastAPI(
    title="Cursor Task Tracker",
    description="MCP + REST API for task management",
    lifespan=combine_lifespans(app_lifespan, mcp_app.lifespan),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/mcp", mcp_app)
app.include_router(api)

# Serve dashboard (production: dashboard/dist)
if DASHBOARD_DIST.exists():
    register_static_and_spa(app)
