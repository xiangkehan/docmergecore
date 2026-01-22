"""配置管理模块

提供设置和密钥的本地/云端存储
"""

import json
import os
import platform
from pathlib import Path
from typing import Optional

from pydantic import BaseModel

from docmergecore.models import ProviderType


class UserSettings(BaseModel):
    """用户设置"""

    default_provider: ProviderType = ProviderType.OLLAMA
    ollama_base_url: str = "http://localhost:11434"
    deepseek_api_key: Optional[str] = None
    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_size: int = 3000
    chunk_overlap: int = 200
    language: str = "zh"


class StorageBackend:
    """存储后端基类"""

    def load(self) -> dict:
        raise NotImplementedError

    def save(self, data: dict):
        raise NotImplementedError


class LocalFileStorage(StorageBackend):
    """本地文件存储"""

    def __init__(self, filename: str = "settings.json"):
        self.filename = filename
        self.path = self._get_config_path() / filename

    def _get_config_path(self) -> Path:
        """获取平台配置路径"""
        system = platform.system()

        if system == "Windows":
            return Path(os.environ.get("APPDATA", ""))
        elif system == "Darwin":
            return Path.home() / "Library" / "Application Support"
        else:
            return Path.home() / ".config"

    def load(self) -> dict:
        if self.path.exists():
            with open(self.path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}

    def save(self, data: dict):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)


class KeysManager:
    """API密钥管理器"""

    def __init__(self, storage: Optional[StorageBackend] = None):
        self.storage = storage or LocalFileStorage("keys.json")
        self._keys: dict[str, str] = {}

    def load(self) -> dict[str, str]:
        """加载密钥"""
        self._keys = self.storage.load()
        return self._keys

    def save(self) -> None:
        """保存密钥"""
        self.storage.save(self._keys)

    def get_key(self, provider: ProviderType) -> Optional[str]:
        """获取密钥"""
        if not self._keys:
            self.load()
        return self._keys.get(provider.value)

    def set_key(self, provider: ProviderType, key: str) -> None:
        """设置密钥"""
        self._keys[provider.value] = key
        self.save()

    def delete_key(self, provider: ProviderType) -> bool:
        """删除密钥"""
        if provider.value in self._keys:
            del self._keys[provider.value]
            self.save()
            return True
        return False

    def list_providers(self) -> list[ProviderType]:
        """列出已配置的提供商"""
        return [ProviderType(k) for k in self._keys.keys()]


class SettingsManager:
    """设置管理器"""

    def __init__(self, storage: Optional[StorageBackend] = None):
        self.storage = storage or LocalFileStorage("settings.json")
        self._settings: UserSettings = UserSettings()

    def load(self) -> UserSettings:
        """加载设置"""
        data = self.storage.load()
        if data:
            self._settings = UserSettings(**data)
        return self._settings

    def save(self, settings: Optional[UserSettings] = None) -> None:
        """保存设置"""
        data = (settings or self._settings).model_dump()
        self.storage.save(data)

    def get_settings(self) -> UserSettings:
        """获取当前设置"""
        return self._settings

    def update_settings(self, **kwargs) -> UserSettings:
        """更新设置"""
        for key, value in kwargs.items():
            if hasattr(self._settings, key):
                setattr(self._settings, key, value)
        self.save()
        return self._settings

    def reset(self) -> UserSettings:
        """重置为默认设置"""
        self._settings = UserSettings()
        self.save()
        return self._settings
