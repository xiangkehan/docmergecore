"""Ollama本地提供商"""

import json
import time
from typing import Optional

import httpx

from docmergecore.models import AIResponse, ProviderType

from .base import AIBaseProvider, ProviderConfig


class OllamaProvider(AIBaseProvider):
    """Ollama本地LLM提供商"""

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.base_url = config.base_url or "http://localhost:11434"
        self.default_model = config.model or "qwen2.5:1.5b"

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def supported_models(self) -> list[str]:
        return ["qwen2.5:1.5b", "qwen2.5", "llama3", "llama3.2", "mistral"]

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> AIResponse:
        model = model or self.default_model

        start_time = time.time()
        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens or 2048,
                    },
                },
            )
            response.raise_for_status()
            data = response.json()

        latency_ms = int((time.time() - start_time) * 1000)

        return self._create_response(
            content=data.get("response", ""),
            model=model,
            prompt_tokens=data.get("prompt_eval_count", 0),
            completion_tokens=data.get("eval_count", 0),
            latency_ms=latency_ms,
        )

    async def generate_streaming(
        self,
        prompt: str,
        model: Optional[str] = None,
    ) -> AsyncIterator[str]:
        model = model or self.default_model

        async with httpx.AsyncClient(timeout=self.config.timeout) as client:
            async with client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": True,
                },
            ) as response:
                async for line in response.aiter_lines():
                    if line:
                        data = json.loads(line)
                        if "response" in data:
                            yield data["response"]

    def is_available(self) -> bool:
        try:
            import httpx

            with httpx.Client(timeout=5) as client:
                response = client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    def validate_config(self) -> bool:
        if not self.base_url:
            return False
        if not self.default_model:
            return False
        return self.is_available()


class OllamaModels:
    """Ollama支持的模型列表"""

    QWEN = "qwen2.5:1.5b"
    QWEN_LARGE = "qwen2.5:7b"
    LLAMA3 = "llama3"
    LLAMA3_2 = "llama3.2"
    MISTRAL = "mistral"
    DEEPSEEK = "deepseek-r1:1.5b"

    @classmethod
    def list_all(cls) -> list[str]:
        return [
            cls.QWEN,
            cls.QWEN_LARGE,
            cls.LLAMA3,
            cls.LLAMA3_2,
            cls.MISTRAL,
            cls.DEEPSEEK,
        ]
