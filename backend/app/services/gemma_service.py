import json

import httpx

from app.core.settings import get_settings


class GemmaService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def generate_structured_triage(self, prompt: str) -> tuple[dict | None, str]:
        if not self.settings.allow_model_inference:
            return None, "rule_engine_only"

        payload = {
            "model": self.settings.ollama_model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.1,
            },
        }

        try:
            with httpx.Client(timeout=self.settings.request_timeout_seconds) as client:
                response = client.post(
                    f"{self.settings.ollama_base_url}/api/generate",
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
        except Exception:
            return None, "rule_engine_only"

        raw_response = body.get("response", "")
        if not raw_response:
            return None, "rule_engine_only"

        try:
            return json.loads(raw_response), self.settings.ollama_model
        except json.JSONDecodeError:
            return None, "rule_engine_only"


gemma_service = GemmaService()
