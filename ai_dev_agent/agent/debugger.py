from core.gemini_client import GeminiClient
from core.file_manager import FileManager
from core.terminal_runner import TerminalRunner
import json

class Debugger:
    SYSTEM_PROMPT = """
    You are an elite debugging engineer. Fix errors precisely with minimal changes.
    Analyze the provided error logs and files, then provide the necessary code fixes.
    
    Respond ONLY in JSON format:
    {
      "fixes": [
        {"file": "string", "content": "string", "explanation": "string"}
      ]
    }
    """

    def __init__(self, gemini_client: GeminiClient, file_manager: FileManager, terminal_runner: TerminalRunner):
        self.gemini = gemini_client
        self.file_manager = file_manager
        self.terminal_runner = terminal_runner

    def debug_and_fix(self, project_name: str, error_log: str, attempt: int = 1) -> bool:
        """Captures error context, gets fix from Gemini, and applies it."""
        files = self.file_manager.list_project_files(project_name)
        # In a real scenario, we might want to read file contents too, but let's keep it lean
        context = {
            "project": project_name,
            "error_log": error_log,
            "attempt": attempt,
            "files": files
        }
        
        response = self.gemini.get_json_response(json.dumps(context), self.SYSTEM_PROMPT)
        fixes = response.get("fixes", [])
        
        if not fixes:
            return False
            
        for fix in fixes:
            self.file_manager.write_file(project_name, fix["file"], fix["content"])
            
        return True
