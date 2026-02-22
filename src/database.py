"""
Database layer - PostgreSQL connection and operations for Cursor Task Tracker.
"""
import hashlib
import secrets
from datetime import datetime, timedelta
from contextlib import contextmanager

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import DB_CONFIG

VALID_STATUSES = ("BACKLOG", "TODO", "IN_PROGRESS", "TESTING", "DONE")
VALID_TASK_TYPES = ("TASK", "BUG", "IMPROVEMENT", "REFACTOR", "RESEARCH")


@contextmanager
def get_conn():
    """Context manager for database connection."""
    conn = psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    """Create all tables if they don't exist."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    token TEXT UNIQUE NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(name, user_id)
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    project_id INTEGER REFERENCES projects(id) ON DELETE CASCADE,
                    title TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'TODO',
                    assigned_agent TEXT DEFAULT 'main',
                    task_type TEXT DEFAULT 'TASK',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    CONSTRAINT check_status CHECK (status IN ('BACKLOG', 'TODO', 'IN_PROGRESS', 'TESTING', 'DONE'))
                );
            """)
            cur.execute("ALTER TABLE tasks ADD COLUMN IF NOT EXISTS task_type TEXT DEFAULT 'TASK';")
            cur.execute("ALTER TABLE tasks DROP CONSTRAINT IF EXISTS check_task_type;")
            cur.execute("""
                ALTER TABLE tasks ADD CONSTRAINT check_task_type
                CHECK (task_type IS NULL OR task_type IN ('TASK', 'BUG', 'IMPROVEMENT', 'REFACTOR', 'RESEARCH'));
            """)
            cur.execute("ALTER TABLE tasks DROP CONSTRAINT IF EXISTS check_status;")
            cur.execute(
                "ALTER TABLE tasks ADD CONSTRAINT check_status "
                "CHECK (status IN ('BACKLOG', 'TODO', 'IN_PROGRESS', 'TESTING', 'DONE'));"
            )
            cur.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id SERIAL PRIMARY KEY,
                    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
                    content TEXT NOT NULL,
                    author TEXT DEFAULT 'AI_Agent',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS task_history (
                    id SERIAL PRIMARY KEY,
                    task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
                    action TEXT NOT NULL,
                    old_value TEXT,
                    new_value TEXT,
                    changed_by TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            cur.execute("""
                ALTER TABLE task_history ADD COLUMN IF NOT EXISTS changed_by TEXT;
            """)
            cur.execute("CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_tasks_project ON tasks(project_id);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_sessions_token ON sessions(token);")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_history_task ON task_history(task_id);")


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def create_user(username: str, password: str) -> dict | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            try:
                cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s) RETURNING id, username, created_at",
                    (username, hash_password(password)),
                )
                row = cur.fetchone()
                return dict(row) if row else None
            except psycopg2.IntegrityError:
                return None


def verify_user(username: str, password: str) -> dict | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username FROM users WHERE username = %s AND password_hash = %s",
                (username, hash_password(password)),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def create_session(user_id: int, expires_minutes: int = 1440) -> str:
    token = secrets.token_urlsafe(32)
    expires_at = datetime.utcnow() + timedelta(minutes=expires_minutes)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO sessions (user_id, token, expires_at) VALUES (%s, %s, %s)",
                (user_id, token, expires_at),
            )
    return token


def verify_session(token: str) -> tuple[bool, dict | None]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT u.id, u.username FROM sessions s
                   JOIN users u ON u.id = s.user_id
                   WHERE s.token = %s AND s.expires_at > CURRENT_TIMESTAMP""",
                (token,),
            )
            row = cur.fetchone()
            if row:
                return True, dict(row)
            return False, None


def delete_session(token: str) -> None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM sessions WHERE token = %s", (token,))


def get_or_create_project(user_id: int, name: str) -> tuple[int, bool]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM projects WHERE user_id = %s AND name = %s", (user_id, name))
            row = cur.fetchone()
            if row:
                return row["id"], False
            cur.execute(
                "INSERT INTO projects (name, user_id) VALUES (%s, %s) RETURNING id",
                (name, user_id),
            )
            return cur.fetchone()["id"], True


def get_project_by_name(user_id: int, name: str) -> dict | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, created_at FROM projects WHERE user_id = %s AND name = %s",
                (user_id, name),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def get_projects(user_id: int) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, created_at FROM projects WHERE user_id = %s ORDER BY created_at DESC",
                (user_id,),
            )
            return [dict(r) for r in cur.fetchall()]


def get_all_projects() -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT p.id, p.name, p.created_at, p.user_id, u.username as owner
                   FROM projects p JOIN users u ON u.id = p.user_id
                   ORDER BY p.created_at DESC""",
            )
            return [dict(r) for r in cur.fetchall()]


def get_project_by_id(project_id: int) -> dict | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT p.id, p.name, p.created_at, p.user_id, u.username as owner
                   FROM projects p JOIN users u ON u.id = p.user_id WHERE p.id = %s""",
                (project_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def create_task(project_id: int, title: str, description: str = "", assigned_agent: str = "main", task_type: str = "TASK") -> int:
    if task_type not in VALID_TASK_TYPES:
        task_type = "TASK"
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO tasks (project_id, title, description, assigned_agent, task_type)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id""",
                (project_id, title, description, assigned_agent, task_type),
            )
            task_id = cur.fetchone()["id"]
            cur.execute(
                "INSERT INTO task_history (task_id, action, new_value, changed_by) VALUES (%s, 'CREATED', %s, %s)",
                (task_id, title, None),
            )
            return task_id


def get_tasks_by_project(project_id: int) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id, project_id, title, description, status, assigned_agent, task_type, created_at
                   FROM tasks WHERE project_id = %s ORDER BY id""",
                (project_id,),
            )
            return [dict(r) for r in cur.fetchall()]


def update_task_status(task_id: int, new_status: str, old_status: str, changed_by: str = None) -> bool:
    if new_status not in VALID_STATUSES:
        return False
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE tasks SET status = %s WHERE id = %s RETURNING id",
                (new_status, task_id),
            )
            if not cur.fetchone():
                return False
            cur.execute(
                "INSERT INTO task_history (task_id, action, old_value, new_value, changed_by) VALUES (%s, 'STATUS_CHANGE', %s, %s, %s)",
                (task_id, old_status, new_status, changed_by or "system"),
            )
            return True


def get_task(task_id: int) -> dict | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, project_id, title, description, status, assigned_agent, task_type, created_at FROM tasks WHERE id = %s",
                (task_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def update_task(task_id: int, title: str = None, description: str = None, assigned_agent: str = None, status: str = None, task_type: str = None, changed_by: str = None) -> bool:
    updates, vals = [], []
    if title is not None:
        updates.append("title = %s")
        vals.append(title)
    if description is not None:
        updates.append("description = %s")
        vals.append(description)
    if assigned_agent is not None:
        updates.append("assigned_agent = %s")
        vals.append(assigned_agent)
    if status is not None and status in VALID_STATUSES:
        updates.append("status = %s")
        vals.append(status)
    if task_type is not None and task_type in VALID_TASK_TYPES:
        updates.append("task_type = %s")
        vals.append(task_type)
    if not updates:
        return True
    vals.append(task_id)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"UPDATE tasks SET {', '.join(updates)} WHERE id = %s RETURNING id",
                vals,
            )
            if cur.fetchone() is None:
                return False
            summary = ", ".join(updates)
            cur.execute(
                "INSERT INTO task_history (task_id, action, new_value, changed_by) VALUES (%s, 'TASK_UPDATED', %s, %s)",
                (task_id, summary[:200], changed_by or "system"),
            )
            return True


def delete_task(task_id: int) -> bool:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM tasks WHERE id = %s RETURNING id", (task_id,))
            return cur.fetchone() is not None


def add_comment(task_id: int, content: str, author: str = "AI_Agent") -> None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO comments (task_id, content, author) VALUES (%s, %s, %s)",
                (task_id, content, author),
            )
            cur.execute(
                "INSERT INTO task_history (task_id, action, new_value, changed_by) VALUES (%s, 'COMMENT_ADDED', %s, %s)",
                (task_id, content[:100], author),
            )


def get_pending_tasks(user_id: int) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT t.id, t.title, t.description, t.assigned_agent, p.name as project_name
                   FROM tasks t JOIN projects p ON p.id = t.project_id
                   WHERE p.user_id = %s AND t.status = 'TODO' ORDER BY t.created_at""",
                (user_id,),
            )
            return [dict(r) for r in cur.fetchall()]


def get_all_pending_tasks() -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT t.id, t.title, t.description, t.assigned_agent, p.name as project_name, u.username as owner
                   FROM tasks t JOIN projects p ON p.id = t.project_id JOIN users u ON u.id = p.user_id
                   WHERE t.status = 'TODO' ORDER BY t.created_at""",
            )
            return [dict(r) for r in cur.fetchall()]


def get_testing_tasks(user_id: int) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT t.id, t.title, t.assigned_agent, p.name as project_name
                   FROM tasks t JOIN projects p ON p.id = t.project_id
                   WHERE p.user_id = %s AND t.status = 'TESTING' ORDER BY t.created_at""",
                (user_id,),
            )
            return [dict(r) for r in cur.fetchall()]


def get_all_testing_tasks() -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT t.id, t.title, t.assigned_agent, p.name as project_name, u.username as owner
                   FROM tasks t JOIN projects p ON p.id = t.project_id JOIN users u ON u.id = p.user_id
                   WHERE t.status = 'TESTING' ORDER BY t.created_at""",
            )
            return [dict(r) for r in cur.fetchall()]


def get_recent_history(limit: int = 20, user_id: int | None = None) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            if user_id is not None:
                cur.execute(
                    """SELECT h.id, h.task_id, h.action, h.old_value, h.new_value, h.changed_by, h.timestamp, t.title, p.name as project_name
                       FROM task_history h JOIN tasks t ON t.id = h.task_id JOIN projects p ON p.id = t.project_id
                       WHERE p.user_id = %s ORDER BY h.timestamp DESC LIMIT %s""",
                    (user_id, limit),
                )
            else:
                cur.execute(
                    """SELECT h.id, h.task_id, h.action, h.old_value, h.new_value, h.changed_by, h.timestamp, t.title, p.name as project_name
                       FROM task_history h JOIN tasks t ON t.id = h.task_id JOIN projects p ON p.id = t.project_id
                       ORDER BY h.timestamp DESC LIMIT %s""",
                    (limit,),
                )
            return [dict(r) for r in cur.fetchall()]


def get_user_id_by_username(username: str) -> int | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE username = %s", (username,))
            row = cur.fetchone()
            return row["id"] if row else None


def get_task_history(task_id: int, limit: int = 20) -> list[dict]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT action, old_value, new_value, changed_by, timestamp
                   FROM task_history WHERE task_id = %s ORDER BY timestamp DESC LIMIT %s""",
                (task_id, limit),
            )
            return [dict(r) for r in cur.fetchall()]


def get_task_project_user(task_id: int) -> int | None:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT p.user_id FROM tasks t JOIN projects p ON p.id = t.project_id WHERE t.id = %s",
                (task_id,),
            )
            row = cur.fetchone()
            return row["user_id"] if row else None
