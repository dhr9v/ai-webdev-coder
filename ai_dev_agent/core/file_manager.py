import os
import shutil
from pathlib import Path

class FileManager:
    def __init__(self, base_dir: str = "./projects"):
        self.base_dir = Path(base_dir).resolve()
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def _get_full_path(self, project_name: str, file_path: str) -> Path:
        """Ensures the file path is within the project directory."""
        full_path = (self.base_dir / project_name / file_path).resolve()
        if not str(full_path).startswith(str(self.base_dir)):
            raise ValueError(f"Access denied: {file_path} is outside the projects directory.")
        return full_path

    def write_file(self, project_name: str, file_path: str, content: str):
        """Creates or updates a file in a specific project."""
        full_path = self._get_full_path(project_name, file_path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        return str(full_path)

    def read_file(self, project_name: str, file_path: str) -> str:
        """Reads a file from a specific project."""
        full_path = self._get_full_path(project_name, file_path)
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        with open(full_path, "r", encoding="utf-8") as f:
            return f.read()

    def list_project_files(self, project_name: str) -> list:
        """Lists all files in a project recursively."""
        project_dir = self.base_dir / project_name
        if not project_dir.exists():
            return []
        
        files = []
        for root, _, filenames in os.walk(project_dir):
            for filename in filenames:
                rel_path = os.path.relpath(os.path.join(root, filename), project_dir)
                files.append(rel_path)
        return files

    def delete_project(self, project_name: str):
        """Safely removes an entire project directory."""
        project_dir = self.base_dir / project_name
        if project_dir.exists() and str(project_dir).startswith(str(self.base_dir)):
            shutil.rmtree(project_dir)
