import json
import os
from pathlib import Path

class MemoryManager:
    def __init__(self, storage_path: str = "logs/memory.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.memory = self._load()

    def _load(self) -> dict:
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return {"projects": {}, "history": []}
        return {"projects": {}, "history": []}

    def save(self):
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.memory, f, indent=4)

    def add_project(self, project_name: str, context: dict):
        self.memory["projects"][project_name] = context
        self.save()

    def get_project(self, project_name: str) -> dict:
        return self.memory["projects"].get(project_name, {})

    def add_history_entry(self, entry: dict):
        self.memory["history"].append(entry)
        self.save()

    def get_history(self) -> list:
        return self.memory["history"]

    def update_project_status(self, project_name: str, status: str):
        if project_name in self.memory["projects"]:
            self.memory["projects"][project_name]["status"] = status
            self.save()
