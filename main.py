"""
Entry point for Cursor Task Tracker.
Run: python main.py  or  uvicorn main:app --reload
"""
import os

import uvicorn

from src.config import DEBUG, HOST, PORT

if __name__ == "__main__":
    uvicorn.run(
        "src.app:app",
        host=os.getenv("HOST", HOST),
        port=int(os.getenv("PORT", PORT)),
        reload=os.getenv("DEBUG", str(DEBUG)).lower() in ("1", "true", "yes"),
    )
