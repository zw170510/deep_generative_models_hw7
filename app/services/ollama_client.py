import httpx

from app.core.config import OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_URL
from app.core.prompts import SYSTEM_PROMPT


class OllamaUnavailableError(RuntimeError):
    """Unable to call the local Ollama service."""


class OllamaClient:
    def __init__(
        self,
        base_url: str = OLLAMA_URL,
        model: str = OLLAMA_MODEL,
        timeout: float = OLLAMA_TIMEOUT,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, prompt: str) -> str:
        try:
            response = httpx.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": prompt},
                    ],
                    "stream": False,
                    "think": False,
                    "options": {"temperature": 0.2, "num_predict": 700},
                },
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
        except (httpx.HTTPError, ValueError) as error:
            raise OllamaUnavailableError(f"無法呼叫 Ollama API：{error}") from error

        answer = data.get("message", {}).get("content", "").strip()
        if not answer:
            raise OllamaUnavailableError("Ollama 回傳空白內容")
        return answer
