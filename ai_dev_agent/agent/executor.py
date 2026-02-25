from core.gemini_client import GeminiClient
from core.file_manager import FileManager
from core.terminal_runner import TerminalRunner
import json

class Executor:
    SYSTEM_PROMPT = """
    You are an expert full-stack developer. Write clean, production-ready code for the requested file.
    Respond ONLY in JSON format:
    {
      "file": "string",
      "content": "string"
    }
    """

    def __init__(self, gemini_client: GeminiClient, file_manager: FileManager, terminal_runner: TerminalRunner):
        self.gemini = gemini_client
        self.file_manager = file_manager
        self.terminal_runner = terminal_runner

    def generate_file_content(self, project_name: str, file_path: str, description: str, context: str) -> str:
        """Requests code from Gemini for a specific file."""
        prompt = f"Project: {project_name}\nFile: {file_path}\nDescription: {description}\nContext: {context}\n\nWrite the code for this file."
        response = self.gemini.get_json_response(prompt, self.SYSTEM_PROMPT)
        
        if "error" in response:
            raise Exception(f"Failed to generate {file_path}: {response['error']}")
            
        return response.get("content", "")

    def execute_plan(self, plan: dict, on_progress: callable = None):
        """Orchestrates file creation and initial setup."""
        project_name = plan["project_name"]
        files = plan["files"]
        
        context = json.dumps(plan, indent=2)
        
        for file_info in files:
            path = file_info["path"]
            desc = file_info["description"]
            if on_progress:
                on_progress(f"Generating {path}...")
            
            content = self.generate_file_content(project_name, path, desc, context)
            self.file_manager.write_file(project_name, path, content)

        if on_progress:
            on_progress("Running setup commands...")
        
        project_path = str(self.file_manager.base_dir / project_name)
        for cmd in plan.get("setup_commands", []):
            if on_progress:
                on_progress(f"Running: {cmd}")
            self.terminal_runner.run_command(cmd, project_path, on_output=on_progress)
