"""
REST API routes for auth, projects, tasks, comments, WebSocket and static serving.
"""
import json

from fastapi import APIRouter, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src import config
from src import database as db
from src.schemas import (
    CommentBody,
    LoginBody,
    ProjectBody,
    RegisterBody,
    StatusBody,
    TaskBody,
    TaskUpdateBody,
)
from src.websocket import emit_event, ws_manager

api = APIRouter()


def get_current_user(request: Request) -> dict:
    auth = request.headers.get("Authorization")
    if not auth or not auth.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    token = auth.split(" ")[1]
    valid, user = db.verify_session(token)
    if not valid or not user:
        raise HTTPException(status_code=401, detail="Неверный или истёкший токен")
    user["is_superuser"] = config.MCP_SUPERUSER and user.get("username") == config.MCP_USERNAME
    return user


# --- Auth ---
@api.post("/api/auth/register")
def api_register(body: RegisterBody):
    if len(body.username) < 3:
        raise HTTPException(400, "Username минимум 3 символа")
    if len(body.password) < 6:
        raise HTTPException(400, "Password минимум 6 символов")
    user = db.create_user(body.username, body.password)
    if not user:
        raise HTTPException(400, "Пользователь уже существует")
    return {"success": True, "message": "Пользователь создан"}


@api.post("/api/auth/login")
def api_login(body: LoginBody):
    user = db.verify_user(body.username, body.password)
    if not user:
        raise HTTPException(401, "Неверный логин или пароль")
    token = db.create_session(user["id"], config.EXPIRE_MINUTES)
    return {
        "success": True,
        "token": token,
        "user": {"id": user["id"], "username": user["username"]},
        "expires_in": config.EXPIRE_MINUTES * 60,
    }


@api.get("/api/auth/me")
def api_me(request: Request):
    user = get_current_user(request)
    return {"user_id": user["id"], "username": user["username"], "is_superuser": user.get("is_superuser", False)}


@api.post("/api/auth/logout")
def api_logout(request: Request):
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        db.delete_session(auth.split(" ")[1])
    return {"success": True}


# --- Recent changes ---
@api.get("/api/recent-changes")
def api_recent_changes(request: Request, limit: int = 10):
    user = get_current_user(request)
    uid = None if user.get("is_superuser") else user["id"]
    return db.get_recent_history(limit=limit, user_id=uid)


# --- Projects ---
@api.get("/api/projects")
def api_get_projects(request: Request):
    user = get_current_user(request)
    if user.get("is_superuser"):
        return db.get_all_projects()
    return db.get_projects(user["id"])


@api.post("/api/projects")
def api_create_project(request: Request, body: ProjectBody):
    user = get_current_user(request)
    try:
        pid, created = db.get_or_create_project(user["id"], body.name)
        if not created:
            raise HTTPException(400, "Проект с таким именем уже существует")
        emit_event("project_created", {"project_name": body.name, "user_id": user["id"]})
        return {"success": True, "id": pid}
    except Exception as e:
        raise HTTPException(400, str(e))


# --- Tasks ---
@api.get("/api/tasks")
def api_get_tasks(request: Request, project: str = "", project_id: int = 0):
    user = get_current_user(request)
    if project_id > 0:
        proj = db.get_project_by_id(project_id)
        if not proj:
            raise HTTPException(404, "Проект не найден")
        if not user.get("is_superuser") and proj["user_id"] != user["id"]:
            raise HTTPException(403, "Нет доступа к проекту")
    else:
        proj = db.get_project_by_name(user["id"], project)
        if not proj:
            raise HTTPException(404, "Проект не найден")
    return db.get_tasks_by_project(proj["id"])


@api.post("/api/tasks")
def api_create_task(request: Request, body: TaskBody):
    user = get_current_user(request)
    if body.project_id > 0:
        proj = db.get_project_by_id(body.project_id)
        if not proj:
            raise HTTPException(404, "Проект не найден")
        if not user.get("is_superuser") and proj["user_id"] != user["id"]:
            raise HTTPException(403, "Нет доступа к проекту")
    else:
        proj = db.get_project_by_name(user["id"], body.project_name)
        if not proj:
            pid, _ = db.get_or_create_project(user["id"], body.project_name)
            proj = {"id": pid}
    task_type = body.task_type if body.task_type in db.VALID_TASK_TYPES else "TASK"
    task_id = db.create_task(proj["id"], body.title, body.description, assigned_agent="main", task_type=task_type)
    emit_event("task_created", {
        "task_id": task_id,
        "title": body.title,
        "project": proj.get("name", body.project_name or ""),
        "source": "manual_dashboard",
    })
    return {"id": task_id, "title": body.title}


@api.put("/api/tasks/{task_id}")
def api_update_task(request: Request, task_id: int, body: TaskUpdateBody):
    user = get_current_user(request)
    task = db.get_task(task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user.get("is_superuser"):
        owner_id = db.get_task_project_user(task_id)
        if owner_id != user["id"]:
            raise HTTPException(403, "Нет доступа к задаче")
    if body.status and body.status not in db.VALID_STATUSES:
        raise HTTPException(400, f"Неверный статус. Доступны: {', '.join(db.VALID_STATUSES)}")
    if body.task_type is not None and body.task_type not in db.VALID_TASK_TYPES:
        raise HTTPException(400, f"Неверный тип задачи. Доступны: {', '.join(db.VALID_TASK_TYPES)}")
    ok = db.update_task(
        task_id,
        title=body.title,
        description=body.description,
        assigned_agent=body.assigned_agent,
        status=body.status,
        task_type=body.task_type,
        changed_by=user.get("username", "unknown"),
    )
    if not ok:
        raise HTTPException(400, "Не удалось обновить")
    emit_event("task_updated", {"task_id": task_id, "title": task["title"]})
    return {"success": True}


@api.get("/api/tasks/{task_id}/history")
def api_task_history(request: Request, task_id: int):
    user = get_current_user(request)
    task = db.get_task(task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user.get("is_superuser"):
        owner_id = db.get_task_project_user(task_id)
        if owner_id != user["id"]:
            raise HTTPException(403, "Нет доступа к задаче")
    return db.get_task_history(task_id)


@api.delete("/api/tasks/{task_id}")
def api_delete_task(request: Request, task_id: int):
    user = get_current_user(request)
    task = db.get_task(task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user.get("is_superuser"):
        owner_id = db.get_task_project_user(task_id)
        if owner_id != user["id"]:
            raise HTTPException(403, "Нет доступа к задаче")
    db.delete_task(task_id)
    return {"success": True}


@api.put("/api/tasks/{task_id}/status")
def api_update_status(request: Request, task_id: int, body: StatusBody):
    user = get_current_user(request)
    task = db.get_task(task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user.get("is_superuser"):
        owner_id = db.get_task_project_user(task_id)
        if owner_id != user["id"]:
            raise HTTPException(403, "Нет доступа к задаче")
    if body.new_status not in db.VALID_STATUSES:
        raise HTTPException(400, f"Неверный статус. Доступны: {', '.join(db.VALID_STATUSES)}")
    ok = db.update_task_status(task_id, body.new_status, task["status"], changed_by=user.get("username", "unknown"))
    if ok:
        emit_event("status_changed", {
            "task_id": task_id,
            "title": task["title"],
            "old_status": task["status"],
            "new_status": body.new_status,
        })
    return {"success": True}


@api.post("/api/comments")
def api_add_comment(request: Request, body: CommentBody):
    user = get_current_user(request)
    task = db.get_task(body.task_id)
    if not task:
        raise HTTPException(404, "Задача не найдена")
    if not user.get("is_superuser"):
        owner_id = db.get_task_project_user(body.task_id)
        if owner_id != user["id"]:
            raise HTTPException(403, "Нет доступа к задаче")
    db.add_comment(body.task_id, body.content, body.author)
    emit_event("comment_added", {
        "task_id": body.task_id,
        "title": task["title"],
        "content": body.content,
        "author": body.author,
    })
    return {"success": True}


# --- WebSocket ---
@api.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            try:
                msg = json.loads(data)
                if msg.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except json.JSONDecodeError:
                pass
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)


# --- Health ---
@api.get("/health")
def health():
    return {"status": "ok"}


def register_static_and_spa(app):
    """Mount dashboard static and SPA fallback. Call from app after creating FastAPI."""
    if not config.DASHBOARD_DIST.exists():
        return
    assets_dir = config.DASHBOARD_DIST / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    sounds_dir = config.DASHBOARD_DIST / "sounds"
    if sounds_dir.exists():
        app.mount("/sounds", StaticFiles(directory=sounds_dir), name="sounds")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path and full_path != "favicon.ico" and not full_path.startswith("api") and not full_path.startswith("mcp"):
            file_path = config.DASHBOARD_DIST / full_path
            if file_path.exists() and file_path.is_file():
                return FileResponse(file_path)
        return FileResponse(config.DASHBOARD_DIST / "index.html")
