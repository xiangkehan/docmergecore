"""提供商模块测试"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from docmergecore.models import ProviderType
from docmergecore.providers import (
    AIBaseProvider,
    OllamaProvider,
    OllamaModels,
    DeepSeekProvider,
    DeepSeekModels,
    ProviderConfig,
    ProviderFactory,
)


class TestProviderConfig:
    """提供商配置测试"""

    def test_create_config(self):
        config = ProviderConfig(
            provider_type=ProviderType.DEEPSEEK,
            api_key="sk-test-key",
            model="deepseek-chat",
        )
        assert config.provider_type == ProviderType.DEEPSEEK
        assert config.api_key == "sk-test-key"
        assert config.model == "deepseek-chat"


class TestOllamaProvider:
    """Ollama提供商测试"""

    def test_provider_name(self):
        config = ProviderConfig(
            provider_type=ProviderType.OLLAMA,
            base_url="http://localhost:11434",
            model="qwen2.5:1.5b",
        )
        provider = OllamaProvider(config)
        assert provider.provider_name == "ollama"

    def test_supported_models(self):
        config = ProviderConfig(provider_type=ProviderType.OLLAMA)
        provider = OllamaProvider(config)
        models = provider.supported_models
        assert "qwen2.5:1.5b" in models
        assert "llama3" in models

    def test_is_available_false(self):
        config = ProviderConfig(provider_type=ProviderType.OLLAMA)
        provider = OllamaProvider(config)
        with patch("httpx.Client") as mock_client:
            mock_client.return_value.get.side_effect = Exception("Connection failed")
            assert provider.is_available() is False


class TestOllamaModels:
    """Ollama模型测试"""

    def test_list_all(self):
        models = OllamaModels.list_all()
        assert len(models) > 0
        assert OllamaModels.QWEN in models

    def test_model_constants(self):
        assert OllamaModels.QWEN == "qwen2.5:1.5b"
        assert OllamaModels.LLAMA3 == "llama3"


class TestDeepSeekProvider:
    """DeepSeek提供商测试"""

    def test_provider_name(self):
        config = ProviderConfig(
            provider_type=ProviderType.DEEPSEEK,
            api_key="sk-test-key",
        )
        provider = DeepSeekProvider(config)
        assert provider.provider_name == "deepseek"

    def test_supported_models(self):
        config = ProviderConfig(provider_type=ProviderType.DEEPSEEK)
        provider = DeepSeekProvider(config)
        models = provider.supported_models
        assert "deepseek-chat" in models
        assert "deepseek-reasoner" in models

    def test_validate_config_missing_key(self):
        config = ProviderConfig(provider_type=ProviderType.DEEPSEEK)
        provider = DeepSeekProvider(config)
        assert provider.validate_config() is False

    def test_validate_config_with_key(self):
        config = ProviderConfig(
            provider_type=ProviderType.DEEPSEEK,
            api_key="sk-test-key",
        )
        provider = DeepSeekProvider(config)
        assert provider.validate_config() is True


class TestDeepSeekModels:
    """DeepSeek模型测试"""

    def test_list_all(self):
        models = DeepSeekModels.list_all()
        assert len(models) == 2
        assert DeepSeekModels.CHAT in models

    def test_context_window(self):
        assert DeepSeekModels.get_context_window("deepseek-chat") == 128000
        assert DeepSeekModels.get_context_window("unknown") == 128000

    def test_max_output(self):
        assert DeepSeekModels.get_max_output("deepseek-chat") == 8000
        assert DeepSeekModels.get_max_output("deepseek-reasoner") == 64000


class TestProviderFactory:
    """提供商工厂测试"""

    def test_register_and_create(self):
        class MockProvider(AIBaseProvider):
            @property
            def provider_name(self):
                return "mock"

            @property
            def supported_models(self):
                return ["mock-model"]

            async def generate(
                self, prompt, model=None, max_tokens=None, temperature=0.7
            ):
                pass

            async def generate_streaming(self, prompt, model=None):
                yield ""

            def is_available(self):
                return True

            def validate_config(self):
                return True

        ProviderFactory.register(ProviderType.OPENAI, MockProvider)
        assert ProviderFactory.is_registered(ProviderType.OPENAI)

        config = ProviderConfig(provider_type=ProviderType.OPENAI)
        provider = ProviderFactory.create(config)
        assert provider.provider_name == "mock"

    def test_create_unregistered(self):
        config = ProviderConfig(provider_type=ProviderType.ANTHROPIC)
        with pytest.raises(ValueError):
            ProviderFactory.create(config)

    def test_list_registered(self):
        registered = ProviderFactory.list_registered()
        assert ProviderType.OLLAMA in registered
