"""
Application configuration from environment.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Database
DB_CONFIG = {
    "dbname": os.getenv("DB_NAME", "cursor_tracker"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
}

# Server
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")
DEBUG = os.getenv("DEBUG", "false").lower() in ("1", "true", "yes")
EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

# MCP
MCP_USERNAME = os.getenv("MCP_DEFAULT_USERNAME", "admin")
MCP_DEFAULT_PROJECT = os.getenv("MCP_DEFAULT_PROJECT", "My Project")
MCP_SUPERUSER = os.getenv("MCP_SUPERUSER", "false").lower() in ("1", "true", "yes")
MCP_ALLOWED_USERNAMES = os.getenv("MCP_ALLOWED_USERNAMES", "").strip()
MCP_AUTO_REGISTER = os.getenv("MCP_AUTO_REGISTER", "true").lower() in ("1", "true", "yes")
MCP_AUTO_REGISTER_PASSWORD = os.getenv("MCP_AUTO_REGISTER_PASSWORD", "changeme")
MCP_AGENT_USERNAMES = [
    u.strip()
    for u in os.getenv(
        "MCP_AGENT_USERNAMES",
        "main,frontend-dev,backend-dev,bug-fixer,refactor-agent,test-agent",
    ).split(",")
    if u and u.strip()
]

# Paths (project root = parent of src)
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DASHBOARD_DIST = PROJECT_ROOT / "dashboard" / "dist"
