from __future__ import annotations
from dataclasses import asdict
from datetime import datetime
from typing import List, Optional
import uuid


class BaseModel:
    """Base class providing common ID and timestamp behavior."""

    def __init__(self, name: str):
        self.id: str = str(uuid.uuid4())[:8]
        self.name: str = name
        self.created_at: str = datetime.now().isoformat(timespec="seconds")

    def to_dict(self) -> dict:
        return asdict(self) if hasattr(self, "__dataclass_fields__") else self.__dict__


class User(BaseModel):
    """A user with a one-to-many relationship to projects."""

    def __init__(self, name: str, email: str = ""):
        super().__init__(name)
        self.email = email
        self.projects: List[Project] = []

    def add_project(self, project: "Project") -> None:
        self.projects.append(project)

    def get_project(self, title: str) -> Optional["Project"]:
        return next((p for p in self.projects if p.title.lower() == title.lower()), None)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at,
            "projects": [p.to_dict() for p in self.projects],
        }


class Project(BaseModel):
    """A project belonging to a user, with a many-to-many relationship to tasks."""

    def __init__(self, title: str, owner: str = ""):
        super().__init__(title)
        self.title = title
        self.owner = owner
        self.tasks: List[Task] = []
        self.completed: bool = False

    def add_task(self, task: "Task") -> None:
        self.tasks.append(task)

    def get_task(self, title: str) -> Optional["Task"]:
        return next((t for t in self.tasks if t.title.lower() == title.lower()), None)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "owner": self.owner,
            "created_at": self.created_at,
            "completed": self.completed,
            "tasks": [t.to_dict() for t in self.tasks],
        }


class Task(BaseModel):
    """A task within a project, supporting contributors (many-to-many)."""

    def __init__(self, title: str, due: str = ""):
        super().__init__(title)
        self.title = title
        self.due = due
        self.completed: bool = False
        self.contributors: List[str] = []

    def mark_complete(self) -> None:
        self.completed = True

    def add_contributor(self, user_name: str) -> None:
        if user_name not in self.contributors:
            self.contributors.append(user_name)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "due": self.due,
            "completed": self.completed,
            "contributors": self.contributors,
            "created_at": self.created_at,
        }
