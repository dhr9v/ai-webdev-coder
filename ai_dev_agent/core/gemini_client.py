import os
import json
import google.genai as genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class GeminiClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment or arguments")
        
        self.client = genai.Client(api_key=self.api_key)
        self.model_id = "gemini-2.0-flash"

    def generate_response(self, prompt: str, system_instruction: str = None) -> str:
        """Generates a response from Gemini with backoff retries."""
        import time
        max_retries = 5
        base_delay = 10  # seconds

        for attempt in range(max_retries):
            try:
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json" if "JSON" in (system_instruction or "") or "JSON" in prompt else "text/plain"
                )
                response = self.client.models.generate_content(
                    model=self.model_id,
                    contents=prompt,
                    config=config
                )
                return response.text
            except Exception as e:
                err_str = str(e).lower()
                if "429" in err_str or "resource_exhausted" in err_str:
                    if attempt < max_retries - 1:
                        delay = base_delay * (2 ** attempt)
                        time.sleep(delay)
                        continue
                return json.dumps({"error": str(e)})

    def get_json_response(self, prompt: str, system_instruction: str = None) -> dict:
        """Helper to get and parse JSON response."""
        response_text = self.generate_response(prompt, system_instruction)
        try:
            # The new SDK might return markdown blocks even with mime_type set in some edge cases
            cleaned = response_text.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:-3]
            elif cleaned.startswith("```"):
                cleaned = cleaned[3:-3]
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON response", "raw": response_text}
