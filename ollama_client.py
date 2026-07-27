import json
import re
import urllib.request
import urllib.error
import logging

class OllamaClient:
    def __init__(self, model: str = "kwangsuklee/Qwen3.5-9B.Q4_K_M-Claude-4.6-Opus-Reasoning-Distilled-v2", base_url: str = "http://localhost:11434/api/generate"):
        self.model = model
        self.base_url = base_url
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)

    def generate(self, prompt: str, system: str = "", format: str = None) -> str:
        """
        Calls the local Ollama API to generate a response.
        :param prompt: The user prompt.
        :param system: Optional system prompt.
        :param format: Set to "json" to enforce JSON output.
        """
        data = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 4096
            }
        }
        if system:
            data["system"] = system
        if format:
            data["format"] = format

        req = urllib.request.Request(
            self.base_url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode("utf-8"))
                return result.get("response", "")
        except urllib.error.URLError as e:
            self.logger.error(f"Failed to connect to Ollama: {e}")
            raise
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse Ollama response: {e}")
            raise

    def generate_json(self, prompt: str, system: str = "") -> dict:
        """
        Calls the model and safely parses the JSON response.
        """
        response_text = self.generate(prompt, system, format="json")
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            self.logger.error("Response was not valid JSON.")
            self.logger.error(f"Raw response: {response_text}")
            raise

    def extract_json_array(self, prompt: str, system: str = "") -> list:
        """
        Generates a plain-text response and extracts the first JSON array found.
        Works even when the model wraps output in reasoning/thinking text.
        """
        response_text = self.generate(prompt, system)
        # Find the first [...] block in the response
        match = re.search(r'(\[.*?\])', response_text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError as e:
                self.logger.error(f"Found JSON array but failed to parse it: {e}")
                self.logger.error(f"Raw match: {match.group(1)[:500]}")
                raise
        # Fallback: try parsing the whole thing
        try:
            result = json.loads(response_text)
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass
        raise ValueError(f"No JSON array found in response. Raw (first 500 chars): {response_text[:500]}")
