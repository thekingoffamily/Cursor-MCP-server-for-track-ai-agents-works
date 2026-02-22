# Cursor Task Tracker — Инструкция для AI

> Поместите этот файл в корень проекта. Cursor будет знать, как работать с MCP task tracker.

## Что это

MCP сервер **task-tracker** управляет задачами для Cursor IDE. Сервер должен быть запущен (`python main.py`) и подключен в `.cursor/mcp.json`.

## Контекст по проекту (правила): PM + Агенты

**PM (Project Manager)** — владелец проектов (0dm1n). Проекты принадлежат PM.

**Агенты** — отдельные пользователи (main, frontend-dev, backend-dev, bug-fixer, refactor-agent, test-agent). Каждый ставит комментарии под своим именем и выполняет свои задачи.

**Пример блока для `.cursorrules` или в начало этого файла:**

```
## Task Tracker (MCP)
В этом проекте для task tracker используй:
- PM (владелец проектов): 0dm1n
- Проект: MyApp
- Агент (кто выполняет, автор комментариев): frontend-dev (или main, backend-dev и т.д.)

При вызовах MCP передавай:
- as_project_owner="0dm1n" — проекты PM
- project_name="MyApp"
- as_user="frontend-dev" — при add_comment (автор) и если агент работает над задачей
- assigned_agent="frontend-dev" — при create_task (кто выполняет)
```

Если блок не указан — используется MCP_DEFAULT_USERNAME как PM и его дефолтный проект.

При первом вызове PM, агенты и проект **сразу регистрируются и создаются** (если `MCP_AUTO_REGISTER=true`). Входа в дашборд не нужно.

## Первый запуск в чате

**Вариант A (рекомендуется):** прочитай ресурс **`setup://welcome`** — там пошаговая инструкция; выполни шаги 1–4, затем работай по таблице Tools.

**Вариант B (вручную):**
1. Вызови **`initialize_workspace(as_project_owner="0dm1n", default_project="MyApp")`** — PM и проект из правил.
2. Прочитай **`setup://roles`** — роли суб-агентов.
3. Вызови **`get_projects_list(as_project_owner="0dm1n")`** или **`projects://list`** — список проектов.
4. Сообщи пользователю, что готов управлять задачами (в чате или канбане: http://localhost:5173).

## MCP Tools

| Tool | Параметры | Когда использовать |
|------|-----------|--------------------|
| `initialize_workspace(as_project_owner?, default_project?)` | PM и проект из правил | При первом сообщении в чате |
| `create_project(name, as_project_owner?)` | PM владеет проектом | Создание нового проекта (PM) |
| `create_task(title, ..., assigned_agent?, task_type?, as_project_owner?)` | PM, project_name, assigned_agent, **task_type** | **НА КАЖДЫЙ ШАГ** — код, решение, план, анализ. task_type: TASK, BUG, IMPROVEMENT, REFACTOR, RESEARCH. |
| `update_task_status(task_id, new_status)` | — | Меняй статус по ходу работы |
| `add_comment(task_id, content, as_user?)` | as_user=assigned_agent — автор | Логируй прогресс **под именем агента** |
| `get_project_board(project_name?, as_project_owner?)` | PM, project_name | Показать доску PM |
| `get_projects_list(as_project_owner?)` | PM | Список проектов PM |
| `get_pending_tasks(as_project_owner?)` | PM | Новые задачи для AI |
| `get_testing_tasks(as_project_owner?)` | PM | Задачи на проверке |

## MCP Resources (читать)

- **`setup://welcome`** — **при первом подключении или при проверке «работает ли MCP»** прочитай этот ресурс: там полная инструкция (инициализация, роли, проект, как работать). Cursor получит всё необходимое и выполнит шаги сам.
- **`setup://roles`** — роли суб-агентов (при старте)
- **`tasks://pending`** — новые задачи (глобальный пользователь сервера)
- **`tasks://testing-queue`** — задачи на проверке
- **`tasks://recent-changes`** — история изменений
- **`projects://list`** — список проектов

Для контекста используй `as_project_owner` (PM) для проектов и `as_user` (агент) для add_comment.

## Жизненный цикл задачи

```
TODO → IN_PROGRESS → TESTING → DONE
```

1. **TODO** — создана, ждёт исполнения  
2. **IN_PROGRESS** — AI работает над задачей  
3. **TESTING** — код готов, ждёт проверки пользователем  
4. **DONE** — только после подтверждения пользователя

**Правило:** никогда не ставь DONE без подтверждения пользователя. Всегда используй TESTING, когда код готов.

**Правило «На каждый шаг»:** создавай задачу на **каждый** шаг — написание кода, принять решение, планирование, рефакторинг, анализ. Даже «Принять решение: использовать X» — отдельная задача.

**Типы задач (task_type):** при create_task указывай тип. На базы, задачи, доработки и прочее — везде один трекер, различай по типу.

| task_type   | Когда использовать |
|-------------|--------------------|
| TASK        | Обычная задача: фича, план, анализ |
| BUG         | Баг, исправление ошибки/краша |
| IMPROVEMENT | Доработка: улучшение UX, качества |
| REFACTOR    | Рефакторинг кода |
| RESEARCH    | Исследование, спайк, выбор технологии |

## Распределение по суб-агентам (`assigned_agent`)

При `create_task` выбирай агента по ключевым словам в title/description:

| Ключевые слова | assigned_agent |
|----------------|----------------|
| UI, component, vue, react, css, style, layout | `frontend-dev` |
| API, database, endpoint, auth, backend, server | `backend-dev` |
| test, spec, coverage, unit, e2e | `test-agent` |
| bug, fix, error, exception, crash | `bug-fixer` |
| refactor, optimize, cleanup, improve | `refactor-agent` |
| Остальное | `main` |

## Типичный workflow

1. Пользователь: «сделай X»  
2. Ты: `create_task("Принять решение: подход к X", ...)` — **на каждый шаг отдельная задача**  
3. Ты: `create_task("Реализовать X", ...)`  
4. Ты: `update_task_status(task_id, "IN_PROGRESS")`  
5. Пишешь код  
6. Ты: `update_task_status(task_id, "TESTING")`  
7. Ты: `add_comment(task_id, "Что сделано: ...", as_user="frontend-dev")`  
8. Ждёшь подтверждения пользователя  
9. Пользователь: «ок» → `update_task_status(task_id, "DONE")`

**Примеры задач на каждый шаг:** «Принять решение: использовать React», «Спланировать структуру API», «Реализовать компонент Login», «Написать unit-тесты».

## Суперпользователь

В `.env` установи `MCP_SUPERUSER=true`. MCP-пользователь (`MCP_DEFAULT_USERNAME`) получит доступ:

- **projects://list** — все проекты всех пользователей (с владельцем)
- **tasks://pending**, **tasks://testing-queue** — все задачи
- **get_project_board(project_id=N)** — любая доска по id
- REST API и дашборд — полный доступ к чужим проектам

## Конфигурация MCP (для справки)

Если task-tracker не подключён, добавь в `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "task-tracker": {
      "url": "http://localhost:8000/mcp"
    }
  }
}
```

Сервер: `python main.py` в репозитории Cursor-MCP-server-for-track-ai-agents-works.

### Ограничение пользователей (опционально)

В `.env` сервера можно задать `MCP_ALLOWED_USERNAMES=dev1,dev2`. Тогда в `as_user` можно передавать только этих пользователей (для безопасности в общем сервере).

### Авторегистрация

В `.env`: `MCP_AUTO_REGISTER=true` (по умолчанию), `MCP_AUTO_REGISTER_PASSWORD=changeme`. При первом вызове с `as_user="dev1"` пользователь `dev1` и проект сразу регистрируются/создаются. Дашборд не нужен.
