"""AI提供商抽象层

定义AI服务接口，支持本地和云端提供商
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import AsyncIterator, Optional

from docmergecore.models import AIResponse, TokenUsage, ProviderType


@dataclass
class ProviderConfig:
    """提供商配置"""

    provider_type: ProviderType
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model: str = ""
    timeout: int = 120


class AIBaseProvider(ABC):
    """AI提供商抽象基类"""

    def __init__(self, config: ProviderConfig):
        self.config = config

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """提供商名称"""
        pass

    @property
    @abstractmethod
    def supported_models(self) -> list[str]:
        """支持的模型列表"""
        pass

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> AIResponse:
        """生成内容"""
        pass

    @abstractmethod
    async def generate_streaming(
        self,
        prompt: str,
        model: Optional[str] = None,
    ) -> AsyncIterator[str]:
        """流式生成内容"""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """检查提供商是否可用"""
        pass

    @abstractmethod
    def validate_config(self) -> bool:
        """验证配置有效性"""
        pass

    def _create_response(
        self,
        content: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        latency_ms: int = 0,
    ) -> AIResponse:
        """创建AI响应对象"""
        return AIResponse(
            content=content,
            model=model,
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=prompt_tokens + completion_tokens,
            ),
            latency_ms=latency_ms,
        )


class ProviderFactory:
    """提供商工厂

    创建和管理AI提供商实例
    """

    _providers: dict[ProviderType, type[AIBaseProvider]] = {}

    @classmethod
    def register(
        cls, provider_type: ProviderType, provider_class: type[AIBaseProvider]
    ) -> None:
        """注册提供商"""
        cls._providers[provider_type] = provider_class

    @classmethod
    def create(cls, config: ProviderConfig) -> AIBaseProvider:
        """创建提供商实例"""
        provider_class = cls._providers.get(config.provider_type)
        if not provider_class:
            raise ValueError(f"未注册的提供商类型: {config.provider_type}")
        return provider_class(config)

    @classmethod
    def is_registered(cls, provider_type: ProviderType) -> bool:
        """检查提供商是否已注册"""
        return provider_type in cls._providers

    @classmethod
    def list_registered(cls) -> list[ProviderType]:
        """列出所有已注册的提供商"""
        return list(cls._providers.keys())
