from core.gemini_client import GeminiClient
import json

class Planner:
    SYSTEM_PROMPT = """
    You are a senior software architect. Your task is to plan a web development project based on a user prompt.
    You must produce a complete implementation plan and file structure.
    
    IMPORTANT: For setup_commands, always use non-interactive flags to avoid user prompts.
    - For npx, use 'npx -y' or 'npx --yes'.
    - For npm install, it is generally non-interactive but ensure no prompts will be shown.
    
    Respond ONLY in JSON format with the following structure:
    {
      "project_name": "string",
      "architecture": "string",
      "files": [
        {"path": "string", "description": "string"}
      ],
      "setup_commands": ["string"],
      "start_command": "string"
    }
    """

    def __init__(self, gemini_client: GeminiClient):
        self.gemini = gemini_client

    def plan_project(self, user_prompt: str) -> dict:
        """Asks Gemini to create a project plan."""
        return self.gemini.get_json_response(user_prompt, self.SYSTEM_PROMPT)
