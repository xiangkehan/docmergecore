"""配置模块测试"""

import tempfile
from pathlib import Path

import pytest

from docmergecore.config import (
    KeysManager,
    LocalFileStorage,
    SettingsManager,
    UserSettings,
)
from docmergecore.models import ProviderType


class TestLocalFileStorage:
    """本地存储测试"""

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("test.json")
            storage.path = Path(tmpdir) / "test.json"

            data = {"key": "value", "number": 42}
            storage.save(data)

            loaded = storage.load()
            assert loaded["key"] == "value"
            assert loaded["number"] == 42

    def test_load_empty(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("empty.json")
            storage.path = Path(tmpdir) / "empty.json"

            loaded = storage.load()
            assert loaded == {}


class TestSettingsManager:
    """设置管理器测试"""

    def test_load_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("settings.json")
            storage.path = Path(tmpdir) / "settings.json"

            manager = SettingsManager(storage)
            settings = manager.load()

            assert settings.default_provider == ProviderType.OLLAMA
            assert settings.chunk_size == 3000
            assert settings.language == "zh"

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("settings.json")
            storage.path = Path(tmpdir) / "settings.json"

            manager = SettingsManager(storage)

            new_settings = UserSettings(
                default_provider=ProviderType.DEEPSEEK,
                chunk_size=5000,
                language="en",
            )
            manager.save(new_settings)

            loaded = manager.load()
            assert loaded.default_provider == ProviderType.DEEPSEEK
            assert loaded.chunk_size == 5000

    def test_update_settings(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("settings.json")
            storage.path = Path(tmpdir) / "settings.json"

            manager = SettingsManager(storage)
            manager.load()

            updated = manager.update_settings(chunk_size=4000, language="en")

            assert updated.chunk_size == 4000
            assert updated.language == "en"


class TestKeysManager:
    """密钥管理器测试"""

    def test_set_and_get_key(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("keys.json")
            storage.path = Path(tmpdir) / "keys.json"

            manager = KeysManager(storage)

            manager.set_key(ProviderType.DEEPSEEK, "sk-test-key")
            key = manager.get_key(ProviderType.DEEPSEEK)

            assert key == "sk-test-key"

    def test_delete_key(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("keys.json")
            storage.path = Path(tmpdir) / "keys.json"

            manager = KeysManager(storage)

            manager.set_key(ProviderType.DEEPSEEK, "sk-test-key")
            result = manager.delete_key(ProviderType.DEEPSEEK)

            assert result is True
            assert manager.get_key(ProviderType.DEEPSEEK) is None

    def test_list_providers(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalFileStorage("keys.json")
            storage.path = Path(tmpdir) / "keys.json"

            manager = KeysManager(storage)

            manager.set_key(ProviderType.DEEPSEEK, "sk-test-key")
            manager.set_key(ProviderType.OPENAI, "sk-openai-key")

            providers = manager.list_providers()

            assert ProviderType.DEEPSEEK in providers
            assert ProviderType.OPENAI in providers


class TestUserSettings:
    """用户设置测试"""

    def test_default_values(self):
        settings = UserSettings()

        assert settings.default_provider == ProviderType.OLLAMA
        assert settings.ollama_base_url == "http://localhost:11434"
        assert settings.chunk_size == 3000
        assert settings.chunk_overlap == 200
        assert settings.language == "zh"

    def test_custom_values(self):
        settings = UserSettings(
            default_provider=ProviderType.DEEPSEEK,
            chunk_size=5000,
            deepseek_api_key="sk-test-key",
        )

        assert settings.default_provider == ProviderType.DEEPSEEK
        assert settings.chunk_size == 5000
        assert settings.deepseek_api_key == "sk-test-key"
