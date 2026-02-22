"""
MCP plugin - FastMCP tools and resources for Cursor Task Tracker.
"""
from fastmcp import FastMCP

from src import config
from src import database as db
from src.websocket import emit_event

mcp = FastMCP(
    name="task-tracker",
    instructions="Task tracker for Cursor IDE. Create projects, tasks, update statuses, add comments. On first connect read setup://welcome and follow the steps.",
)


def _get_mcp_user_id() -> int:
    uid = db.get_user_id_by_username(config.MCP_USERNAME)
    if uid is None:
        if config.MCP_AUTO_REGISTER:
            user = db.create_user(config.MCP_USERNAME, config.MCP_AUTO_REGISTER_PASSWORD)
            if user:
                return user["id"]
        raise ValueError(f"MCP user '{config.MCP_USERNAME}' not found. Register in dashboard first.")
    return uid


def _get_user_id(as_user: str = "") -> int:
    username = (as_user or "").strip() or config.MCP_USERNAME
    if config.MCP_ALLOWED_USERNAMES and username != config.MCP_USERNAME:
        allowed = [u.strip() for u in config.MCP_ALLOWED_USERNAMES.split(",") if u.strip()]
        if allowed and username not in allowed:
            raise ValueError(f"User '{username}' not in MCP_ALLOWED_USERNAMES. Allowed: {', '.join(allowed)}")
    uid = db.get_user_id_by_username(username)
    if uid is None:
        if config.MCP_AUTO_REGISTER:
            user = db.create_user(username, config.MCP_AUTO_REGISTER_PASSWORD)
            if user:
                return user["id"]
        raise ValueError(f"User '{username}' not found. Register in dashboard first.")
    return uid


def _ensure_default_project(user_id: int, default_project: str = "") -> str:
    proj_name = (default_project or "").strip() or config.MCP_DEFAULT_PROJECT
    projects = db.get_projects(user_id)
    if not projects:
        db.get_or_create_project(user_id, proj_name)
        emit_event("project_created", {"project_name": proj_name, "user_id": user_id})
        return proj_name
    return projects[0]["name"]


def _ensure_agent_users() -> None:
    for username in config.MCP_AGENT_USERNAMES:
        if db.get_user_id_by_username(username) is None and config.MCP_AUTO_REGISTER:
            db.create_user(username, config.MCP_AUTO_REGISTER_PASSWORD)


def _project_owner_id(as_project_owner: str = "", as_user: str = "") -> int:
    username = (as_project_owner or "").strip() or (as_user or "").strip() or config.MCP_USERNAME
    return _get_user_id(username)


def on_startup():
    """Call after init_db to ensure agent users exist."""
    _ensure_agent_users()


def _welcome_instructions() -> str:
    """Full onboarding + rules for first connection or MCP check."""
    pm = config.MCP_USERNAME
    proj = config.MCP_DEFAULT_PROJECT
    return f"""# ✅ MCP task-tracker работает

Сервер задач подключён. **Сделай по шагам ниже** — тогда проект, роли и доска будут готовы, и ты сможешь работать с задачами.

---

## Шаг 1: Контекст из этого репозитория

В `.cursorrules` или в начале чата заданы **PM** (владелец проектов) и **имя проекта**.  
По умолчанию на сервере: PM=`{pm}`, проект=`{proj}`. Если в репозитории другие — подставь их в вызовы ниже.

---

## Шаг 2: Инициализация (обязательно)

Вызови один раз:

```
initialize_workspace(as_project_owner="<PM из правил>", default_project="<имя проекта из правил>")
```

Пример: `initialize_workspace(as_project_owner="0dm1n", default_project="MyApp")`  
Так создадутся пользователь PM, проект и агенты (main, frontend-dev, backend-dev, bug-fixer, refactor-agent, test-agent).

---

## Шаг 3: Роли агентов

Прочитай ресурс **setup://roles** — там таблица агентов и ключевые слова для assigned_agent.

---

## Шаг 4: Проверка

Вызови `get_projects_list(as_project_owner="<PM>")` — должен появиться твой проект.  
Канбан-доска: http://localhost:5173 (или тот хост, где запущен дашборд).

---

## Дальше: как работать

| Действие | Tool |
|----------|------|
| Создать задачу (на каждый шаг: код, план, баг, доработка) | `create_task(title, project_name="...", assigned_agent="...", task_type="TASK"|"BUG"|"IMPROVEMENT"|"REFACTOR"|"RESEARCH", as_project_owner="<PM>")` |
| Сменить статус | `update_task_status(task_id, "IN_PROGRESS"|"TESTING"|"DONE")` |
| Комментарий от имени агента | `add_comment(task_id, "текст", as_user=assigned_agent)` |
| Список проектов | `get_projects_list(as_project_owner="<PM>")` |
| Задачи к выполнению | `get_pending_tasks(as_project_owner="<PM>")` |
| Задачи на проверке | `get_testing_tasks(as_project_owner="<PM>")` |
| Доска проекта | `get_project_board(project_name="...", as_project_owner="<PM>")` |

**Типы задач (task_type):** TASK — задача, BUG — баг, IMPROVEMENT — доработка, REFACTOR — рефакторинг, RESEARCH — исследование. Всегда указывай тип при create_task.

**Жизненный цикл:** TODO → IN_PROGRESS → TESTING → DONE. В DONE переводи только после подтверждения пользователя. Когда код готов — ставь TESTING.

**Правило:** На каждый шаг создавай задачу (create_task). add_comment вызывай с as_user=assigned_agent.

После выполнения шагов 1–4 можешь сообщить пользователю: «Трекер готов, проект и роли созданы. Работаю с задачами по правилам выше.» 
"""


@mcp.resource("setup://welcome")
def setup_welcome() -> str:
    """First connection / MCP check: read this to get full instructions. Execute steps 1–4, then work with tasks by the table."""
    return _welcome_instructions()


@mcp.tool
def initialize_workspace(as_user: str = "", default_project: str = "", as_project_owner: str = "") -> str:
    """Initialize workspace. Use as_project_owner (PM) and default_project from rules. Agents: as_user from rules."""
    pm_id = _project_owner_id(as_project_owner, as_user)
    project_name = _ensure_default_project(pm_id, default_project)
    super_note = "\n🔑 Режим суперпользователя: доступ ко всем доскам и задачам всех пользователей." if config.MCP_SUPERUSER else ""
    return f"""✅ Рабочее пространство инициализировано.

📁 Проект (PM): {project_name}{super_note}

👥 Агенты (отдельные пользователи, комментарии под их именем):
- main — координация, общие задачи
- frontend-dev — UI, Vue, React, CSS, HTML, вёрстка
- backend-dev — API, БД, серверная логика, auth
- bug-fixer — исправление багов, debugging
- refactor-agent — рефакторинг, оптимизация
- test-agent — unit/integration/e2e тесты

Вы можете управлять задачами в чате (через MCP tools) или в канбан-доске: http://localhost:5173"""


@mcp.tool
def create_project(name: str, as_user: str = "", as_project_owner: str = "") -> str:
    """Create project. PM owns it — use as_project_owner from rules."""
    user_id = _project_owner_id(as_project_owner, as_user)
    pid, created = db.get_or_create_project(user_id, name)
    if created:
        emit_event("project_created", {"project_name": name, "user_id": user_id})
        return f"Проект '{name}' создан."
    return f"Проект '{name}' уже существует."


@mcp.tool
def create_task(
    title: str,
    project_name: str = "",
    description: str = "",
    assigned_agent: str = "main",
    task_type: str = "TASK",
    as_user: str = "",
    as_project_owner: str = "",
) -> str:
    """Create task in PM's project. task_type: TASK|BUG|IMPROVEMENT|REFACTOR|RESEARCH. Use as_project_owner (PM), project_name from rules. assigned_agent = кто выполняет."""
    if task_type not in db.VALID_TASK_TYPES:
        task_type = "TASK"
    pm_id = _project_owner_id(as_project_owner, as_user)
    if not project_name:
        project_name = _ensure_default_project(pm_id)
    project = db.get_project_by_name(pm_id, project_name)
    if not project:
        pid, _ = db.get_or_create_project(pm_id, project_name)
    else:
        pid = project["id"]
    task_id = db.create_task(pid, title, description, assigned_agent, task_type=task_type)
    emit_event("task_created", {
        "task_id": task_id,
        "title": title,
        "project": project_name,
        "source": "ai_agent",
    })
    return f"Задача #{task_id} '{title}' создана."


@mcp.tool
def update_task_status(task_id: int, new_status: str) -> str:
    """Update task status. Valid: TODO, IN_PROGRESS, TESTING, DONE."""
    task = db.get_task(task_id)
    if not task:
        return f"Задача #{task_id} не найдена."
    old_status = task["status"]
    if new_status not in db.VALID_STATUSES:
        return f"Неверный статус. Доступны: {', '.join(db.VALID_STATUSES)}"
    ok = db.update_task_status(task_id, new_status, old_status)
    if ok:
        emit_event("status_changed", {
            "task_id": task_id,
            "title": task["title"],
            "old_status": old_status,
            "new_status": new_status,
        })
        return f"✅ Статус задачи #{task_id} изменен: {old_status} → {new_status}"
    return f"Ошибка обновления задачи #{task_id}"


@mcp.tool
def add_comment(task_id: int, content: str, author: str = "", as_user: str = "") -> str:
    """Add comment. Use as_user (agent) from rules — author=as_user, комментарий идёт от имени агента."""
    task = db.get_task(task_id)
    if not task:
        return f"Задача #{task_id} не найдена."
    author = (author or "").strip() or (as_user or "").strip() or "AI_Agent"
    db.add_comment(task_id, content, author)
    emit_event("comment_added", {
        "task_id": task_id,
        "title": task["title"],
        "content": content,
        "author": author,
    })
    return "Комментарий добавлен."


@mcp.tool
def get_project_board(project_name: str = "", project_id: int = 0, as_user: str = "", as_project_owner: str = "") -> str:
    """Get board of PM's project. Use as_project_owner (PM) and project_name from rules.
    For superuser: use project_id to access any board (see projects://list for ids)."""
    user_id = _project_owner_id(as_project_owner, as_user)
    if project_id > 0 and config.MCP_SUPERUSER:
        project = db.get_project_by_id(project_id)
        if not project:
            return f"Проект #{project_id} не найден."
        tasks = db.get_tasks_by_project(project["id"])
        header = f"Доска #{project_id} '{project['name']}' (владелец: {project['owner']}):"
    else:
        if not project_name:
            project_name = _ensure_default_project(user_id, "")
        project = db.get_project_by_name(user_id, project_name)
        if not project:
            return f"Проект '{project_name}' не найден."
        tasks = db.get_tasks_by_project(project["id"])
        header = f"Доска проекта '{project_name}':"
    lines = [header]
    for t in tasks:
        lines.append(f"- #{t['id']} [{t['status']}] {t['title']}")
    return "\n".join(lines) if lines else "Нет задач."


@mcp.resource("tasks://pending")
def tasks_pending() -> str:
    """Tasks waiting for AI to process (TODO status). Superuser sees all users' tasks."""
    user_id = _get_mcp_user_id()
    tasks = db.get_all_pending_tasks() if config.MCP_SUPERUSER else db.get_pending_tasks(user_id)
    if not tasks:
        return "📋 Нет новых задач для AI."
    lines = ["📋 Новые задачи для AI:" + (" (все пользователи)" if config.MCP_SUPERUSER else ""), ""]
    for t in tasks:
        owner = f" | {t['owner']}" if config.MCP_SUPERUSER and t.get("owner") else ""
        lines.append(f"#{t['id']} | {t['title']}{owner}")
        if t.get("description"):
            lines.append(f"   Описание: {t['description']}")
        lines.append("")
    return "\n".join(lines).strip()


@mcp.resource("tasks://testing-queue")
def tasks_testing() -> str:
    """Tasks awaiting user verification (TESTING status). Superuser sees all users' tasks."""
    user_id = _get_mcp_user_id()
    tasks = db.get_all_testing_tasks() if config.MCP_SUPERUSER else db.get_testing_tasks(user_id)
    if not tasks:
        return "🧪 Нет задач в очереди проверки."
    lines = [f"🧪 Ожидает проверки ({len(tasks)})" + (" (все пользователи)" if config.MCP_SUPERUSER else "") + ":", ""]
    for t in tasks:
        owner = f" | {t['owner']}" if config.MCP_SUPERUSER and t.get("owner") else ""
        lines.append(f"#{t['id']} | {t['title']}{owner}")
        lines.append(f"   🤖 Агент: {t['assigned_agent']}")
        lines.append("")
    return "\n".join(lines).strip()


@mcp.resource("tasks://recent-changes")
def tasks_recent_changes() -> str:
    """Recent task changes (history)."""
    history = db.get_recent_history(20)
    if not history:
        return "📜 Нет недавних изменений."
    lines = ["📜 Последние изменения:", ""]
    for h in history:
        action = h["action"]
        title = h.get("title", "")
        if action == "STATUS_CHANGE":
            lines.append(f"[{h['timestamp']}] STATUS_CHANGE: {title}")
            lines.append(f"   {h['old_value']} → {h['new_value']}")
        else:
            lines.append(f"[{h['timestamp']}] {action}: {h.get('new_value', '')}")
        lines.append("")
    return "\n".join(lines).strip()


@mcp.resource("setup://roles")
def setup_roles() -> str:
    """Sub-agent roles and assignment rules. Read at startup."""
    return """👥 РОЛИ: PM + АГЕНТЫ

**PM (Project Manager)** — владелец проектов (as_project_owner). Задачи в его проектах.

**Агенты** — отдельные пользователи (main, frontend-dev, backend-dev, bug-fixer, refactor-agent, test-agent):
- При add_comment передавай as_user=assigned_agent — комментарий идёт от имени агента
- assigned_agent выбирай по ключевым словам:

| Агент          | Специализация                          | Ключевые слова                          |
|----------------|----------------------------------------|-----------------------------------------|
| main           | Координация, общие задачи              | —                                        |
| frontend-dev   | UI, Vue, React, CSS, HTML, вёрстка     | UI, component, vue, react, css, style    |
| backend-dev    | API, БД, серверная логика, auth        | API, database, endpoint, auth, backend   |
| bug-fixer      | Исправление багов, debugging           | bug, fix, error, exception, crash        |
| refactor-agent | Рефакторинг, оптимизация               | refactor, optimize, cleanup, improve     |
| test-agent     | Unit/integration/e2e тесты             | test, spec, coverage, unit, e2e          |

Правило: create_task — assigned_agent = кто выполняет. add_comment — as_user = assigned_agent (автор комментария)."""


@mcp.resource("projects://list")
def projects_list() -> str:
    """List of all projects. Superuser sees all projects from all users with owner. Use project_id for get_project_board."""
    user_id = _get_mcp_user_id()
    _ensure_default_project(user_id)
    if config.MCP_SUPERUSER:
        projects = db.get_all_projects()
    else:
        projects = db.get_projects(user_id)
    if not projects:
        return "📁 Нет проектов."
    lines = ["📁 Проекты:" + (" (все пользователи)" if config.MCP_SUPERUSER else ""), ""]
    for p in projects:
        created = str(p["created_at"])[:10] if p.get("created_at") else "?"
        owner = f" | владелец: {p['owner']}" if config.MCP_SUPERUSER and p.get("owner") else ""
        lines.append(f"#{p['id']} | {p['name']} (создан: {created}){owner}")
    return "\n".join(lines)


@mcp.tool
def get_projects_list(as_user: str = "", as_project_owner: str = "") -> str:
    """List PM's projects. Use as_project_owner (PM) from rules."""
    user_id = _project_owner_id(as_project_owner, as_user)
    _ensure_default_project(user_id)
    if config.MCP_SUPERUSER and not as_user:
        projects = db.get_all_projects()
    else:
        projects = db.get_projects(user_id)
    if not projects:
        return "📁 Нет проектов."
    lines = ["📁 Проекты:", ""]
    for p in projects:
        created = str(p["created_at"])[:10] if p.get("created_at") else "?"
        owner = f" | владелец: {p['owner']}" if p.get("owner") else ""
        lines.append(f"#{p['id']} | {p['name']} (создан: {created}){owner}")
    return "\n".join(lines)


@mcp.tool
def get_pending_tasks(as_user: str = "", as_project_owner: str = "") -> str:
    """Tasks in TODO for AI. Use as_project_owner (PM) from rules — задачи из проектов PM."""
    user_id = _project_owner_id(as_project_owner, as_user)
    tasks = db.get_all_pending_tasks() if (config.MCP_SUPERUSER and not as_user) else db.get_pending_tasks(user_id)
    if not tasks:
        return "📋 Нет новых задач для AI."
    lines = ["📋 Новые задачи для AI:", ""]
    for t in tasks:
        owner = f" | {t['owner']}" if t.get("owner") else ""
        lines.append(f"#{t['id']} | {t['title']}{owner}")
        if t.get("description"):
            lines.append(f"   Описание: {t['description']}")
        lines.append("")
    return "\n".join(lines).strip()


@mcp.tool
def get_testing_tasks(as_user: str = "", as_project_owner: str = "") -> str:
    """Tasks in TESTING. Use as_project_owner (PM) from rules — задачи из проектов PM."""
    user_id = _project_owner_id(as_project_owner, as_user)
    tasks = db.get_all_testing_tasks() if (config.MCP_SUPERUSER and not as_user) else db.get_testing_tasks(user_id)
    if not tasks:
        return "🧪 Нет задач в очереди проверки."
    lines = [f"🧪 Ожидает проверки ({len(tasks)}):", ""]
    for t in tasks:
        owner = f" | {t['owner']}" if t.get("owner") else ""
        lines.append(f"#{t['id']} | {t['title']}{owner}")
        lines.append(f"   🤖 Агент: {t['assigned_agent']}")
        lines.append("")
    return "\n".join(lines).strip()
