from core.gemini_client import GeminiClient
from core.file_manager import FileManager
import json

class Editor:
    SYSTEM_PROMPT = """
    You are a code refactoring specialist. Apply multi-file edits safely.
    You will receive a list of files and a change request.
    
    Respond ONLY in JSON format:
    {
      "edits": [
        {"file": "string", "action": "replace", "content": "string"}
      ]
    }
    """

    def __init__(self, gemini_client: GeminiClient, file_manager: FileManager):
        self.gemini = gemini_client
        self.file_manager = file_manager

    def apply_edits(self, project_name: str, change_request: str):
        """Requests and applies edits to multiple files."""
        # Provide current file structure and brief contents as context if needed
        files = self.file_manager.list_project_files(project_name)
        context = f"Project: {project_name}\nFiles: {', '.join(files)}\nRequest: {change_request}"
        
        response = self.gemini.get_json_response(context, self.SYSTEM_PROMPT)
        edits = response.get("edits", [])
        
        for edit in edits:
            if edit["action"] == "replace":
                self.file_manager.write_file(project_name, edit["file"], edit["content"])
            # Future actions: 'delete', 'modify' (with search/replace)
