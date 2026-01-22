"""Supabase集成模块

提供认证和云端数据存储
"""

from typing import Any, Optional

from supabase import Client, create_client


class SupabaseClient:
    """Supabase客户端

    处理认证和云端数据存储
    """

    def __init__(
        self,
        url: str,
        key: str,
    ):
        self.url = url
        self.key = key
        self._client: Optional[Client] = None

    def connect(self) -> None:
        """建立连接"""
        self._client = create_client(self.url, self.key)

    def is_connected(self) -> bool:
        """检查连接状态"""
        return self._client is not None

    def authenticate_email(self, email: str, password: str) -> dict:
        """邮箱密码认证"""
        if not self._client:
            self.connect()
        result = self._client.auth.sign_in_with_password(
            {"email": email, "password": password}
        )
        return self._parse_auth_result(result)

    def authenticate_anonymous(self) -> dict:
        """匿名认证"""
        if not self._client:
            self.connect()
        result = self._client.auth.sign_in_anonymous()
        return self._parse_auth_result(result)

    def authenticate_signup(self, email: str, password: str) -> dict:
        """用户注册"""
        if not self._client:
            self.connect()
        result = self._client.auth.sign_up({"email": email, "password": password})
        return self._parse_auth_result(result)

    def sign_out(self) -> None:
        """退出登录"""
        if self._client:
            self._client.auth.sign_out()

    def get_user(self) -> Optional[dict]:
        """获取当前用户"""
        if not self._client:
            return None
        user = self._client.auth.get_user()
        return user.user if user else None

    def _parse_auth_result(self, result) -> dict:
        """解析认证结果"""
        if hasattr(result, "user") and hasattr(result, "session"):
            return {
                "user": {
                    "id": result.user.id,
                    "email": result.user.email,
                },
                "access_token": result.session.access_token,
                "refresh_token": result.session.refresh_token,
            }
        return {}

    def save_user_key(
        self,
        user_id: str,
        provider: str,
        api_key: str,
    ) -> dict:
        """保存用户API密钥"""
        if not self._client:
            self.connect()
        result = (
            self._client.table("user_keys")
            .upsert(
                {
                    "user_id": user_id,
                    "provider": provider,
                    "api_key": api_key,
                }
            )
            .execute()
        )
        return result.data

    def get_user_keys(self, user_id: str) -> dict[str, str]:
        """获取用户所有API密钥"""
        if not self._client:
            self.connect()
        result = (
            self._client.table("user_keys").select("*").eq("user_id", user_id).execute()
        )
        keys = {}
        for item in result.data:
            keys[item["provider"]] = item["api_key"]
        return keys

    def save_task_history(
        self,
        user_id: str,
        task_data: dict,
    ) -> dict:
        """保存任务历史"""
        if not self._client:
            self.connect()
        result = (
            self._client.table("task_history")
            .insert(
                {
                    "user_id": user_id,
                    "task_data": task_data,
                }
            )
            .execute()
        )
        return result.data

    def get_task_history(
        self,
        user_id: str,
        limit: int = 50,
    ) -> list[dict]:
        """获取任务历史"""
        if not self._client:
            self.connect()
        result = (
            self._client.table("task_history")
            .select("*")
            .eq("user_id", user_id)
            .order("created_at", desc=True)
            .limit(limit)
            .execute()
        )
        return result.data or []

    def delete_task_history(
        self,
        task_id: str,
    ) -> bool:
        """删除任务历史"""
        if not self._client:
            self.connect()
        result = self._client.table("task_history").delete().eq("id", task_id).execute()
        return len(result.data) > 0


def create_supabase_client(
    url: str,
    key: str,
) -> SupabaseClient:
    """创建Supabase客户端"""
    return SupabaseClient(url, key)
