"""
Pydantic request/response models for API.
"""
from pydantic import BaseModel


class RegisterBody(BaseModel):
    username: str
    password: str


class LoginBody(BaseModel):
    username: str
    password: str


class ProjectBody(BaseModel):
    name: str


class TaskBody(BaseModel):
    project_id: int = 0
    project_name: str = ""
    title: str
    description: str = ""
    task_type: str = "TASK"


class StatusBody(BaseModel):
    task_id: int
    new_status: str


class TaskUpdateBody(BaseModel):
    title: str | None = None
    description: str | None = None
    assigned_agent: str | None = None
    status: str | None = None
    task_type: str | None = None


class CommentBody(BaseModel):
    task_id: int
    content: str
    author: str = "AI_Agent"
