import json
import os
from typing import List
from .models import User, Project, Task

DEFAULT_DB = os.path.join(os.path.dirname(__file__), "..", "data", "db.json")


class Storage:
    """Handles loading and saving tracker data to JSON."""

    def __init__(self, path: str = DEFAULT_DB):
        self.path = os.path.abspath(path)
        self.users: List[User] = []
        self.load()

    def load(self) -> None:
        if not os.path.exists(self.path):
            self.users = []
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
            self.users = self._deserialize(raw.get("users", []))
        except (json.JSONDecodeError, OSError) as e:
            print(f"[warn] Could not read data file ({e}). Starting fresh.")
            self.users = []

    def _deserialize(self, users_raw: list) -> List[User]:
        users = []
        for u in users_raw:
            user = User(u["name"], u.get("email", ""))
            user.id = u.get("id", user.id)
            user.created_at = u.get("created_at", user.created_at)
            for p in u.get("projects", []):
                proj = Project(p["title"], p.get("owner", user.name))
                proj.id = p.get("id", proj.id)
                proj.completed = p.get("completed", False)
                for t in p.get("tasks", []):
                    task = Task(t["title"], t.get("due", ""))
                    task.id = t.get("id", task.id)
                    task.completed = t.get("completed", False)
                    task.contributors = t.get("contributors", [])
                    proj.add_task(task)
                user.add_project(proj)
            users.append(user)
        return users

    def save(self) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        payload = {"users": [u.to_dict() for u in self.users]}
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
        except OSError as e:
            print(f"[error] Could not save data: {e}")

    def find_user(self, name: str):
        return next((u for u in self.users if u.name.lower() == name.lower()), None)

    def find_project(self, user_name: str, title: str):
        user = self.find_user(user_name)
        return user.get_project(title) if user else None
