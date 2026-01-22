"""DeepSeek云端提供商"""

import time
from typing import Optional

from openai import AsyncOpenAI

from docmergecore.models import AIResponse, ProviderType

from .base import AIBaseProvider, ProviderConfig


class DeepSeekProvider(AIBaseProvider):
    """DeepSeek V3 云端AI提供商"""

    DEFAULT_MODEL = "deepseek-chat"

    def __init__(self, config: ProviderConfig):
        super().__init__(config)
        self.base_url = "https://api.deepseek.com"
        self.default_model = config.model or self.DEFAULT_MODEL
        self._client: Optional[AsyncOpenAI] = None

    @property
    def provider_name(self) -> str:
        return "deepseek"

    @property
    def supported_models(self) -> list[str]:
        return ["deepseek-chat", "deepseek-reasoner"]

    def _get_client(self) -> AsyncOpenAI:
        """获取异步OpenAI客户端"""
        if self._client is None:
            self._client = AsyncOpenAI(
                api_key=self.config.api_key,
                base_url=self.base_url,
            )
        return self._client

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> AIResponse:
        model = model or self.default_model
        client = self._get_client()

        start_time = time.time()
        response = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens or 2048,
            temperature=temperature,
        )
        latency_ms = int((time.time() - start_time) * 1000)

        choice = response.choices[0]
        usage = response.usage

        return self._create_response(
            content=choice.message.content or "",
            model=model,
            prompt_tokens=usage.prompt_tokens if usage else 0,
            completion_tokens=usage.completion_tokens if usage else 0,
            latency_ms=latency_ms,
        )

    async def generate_streaming(
        self,
        prompt: str,
        model: Optional[str] = None,
    ) -> AsyncIterator[str]:
        model = model or self.default_model
        client = self._get_client()

        stream = await client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

    def is_available(self) -> bool:
        if not self.config.api_key:
            return False
        try:
            import httpx

            with httpx.Client(timeout=10) as client:
                response = client.get(
                    "https://api.deepseek.com",
                    headers={"Authorization": f"Bearer {self.config.api_key}"},
                )
                return response.status_code in [200, 401, 403]
        except Exception:
            return False

    def validate_config(self) -> bool:
        if not self.config.api_key:
            return False
        return True


class DeepSeekModels:
    """DeepSeek支持的模型列表"""

    CHAT = "deepseek-chat"
    REASONER = "deepseek-reasoner"

    @classmethod
    def list_all(cls) -> list[str]:
        return [cls.CHAT, cls.REASONER]

    @classmethod
    def get_context_window(cls, model: str) -> int:
        """获取模型的上下文窗口大小"""
        windows = {
            cls.CHAT: 128000,
            cls.REASONER: 128000,
        }
        return windows.get(model, 128000)

    @classmethod
    def get_max_output(cls, model: str) -> int:
        """获取模型的最大输出长度"""
        outputs = {
            cls.CHAT: 8000,
            cls.REASONER: 64000,
        }
        return outputs.get(model, 8000)
