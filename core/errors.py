"""异常处理模块

定义完整的异常体系
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from docmergecore.models import ProcessingStage


class ErrorCategory(Enum):
    """错误类别"""

    EXTRACTION = "extraction"
    AI_PROVIDER = "ai_provider"
    CONFIGURATION = "configuration"
    VALIDATION = "validation"
    IO = "io"
    UNKNOWN = "unknown"


@dataclass
class DocMergeError(Exception):
    """DocMerge异常基类"""

    message: str
    category: ErrorCategory = ErrorCategory.UNKNOWN
    stage: Optional[ProcessingStage] = None
    recoverable: bool = True
    retry_after: Optional[int] = None
    details: Optional[dict] = None

    def __str__(self):
        return f"[{self.category.value}] {self.message}"


class ExtractionError(DocMergeError):
    """文档提取异常"""

    def __init__(
        self,
        message: str,
        file_path: Optional[str] = None,
        recoverable: bool = True,
    ):
        super().__init__(
            message=message,
            category=ErrorCategory.EXTRACTION,
            stage=ProcessingStage.EXTRACTION,
            recoverable=recoverable,
            details={"file_path": file_path} if file_path else None,
        )


class AIProviderError(DocMergeError):
    """AI服务异常"""

    def __init__(
        self,
        message: str,
        provider: str,
        recoverable: bool = True,
        retry_after: Optional[int] = None,
    ):
        super().__init__(
            message=message,
            category=ErrorCategory.AI_PROVIDER,
            stage=ProcessingStage.AI_ANALYSIS,
            recoverable=recoverable,
            retry_after=retry_after,
            details={"provider": provider},
        )


class ConfigurationError(DocMergeError):
    """配置异常"""

    def __init__(
        self,
        message: str,
        config_key: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            category=ErrorCategory.CONFIGURATION,
            stage=None,
            recoverable=False,
            details={"config_key": config_key} if config_key else None,
        )


class ValidationError(DocMergeError):
    """验证异常"""

    def __init__(
        self,
        message: str,
        field: Optional[str] = None,
    ):
        super().__init__(
            message=message,
            category=ErrorCategory.VALIDATION,
            stage=None,
            recoverable=False,
            details={"field": field} if field else None,
        )


class TimeoutError(DocMergeError):
    """超时异常"""

    def __init__(
        self,
        message: str,
        stage: ProcessingStage,
        elapsed_seconds: float,
    ):
        super().__init__(
            message=message,
            category=ErrorCategory.UNKNOWN,
            stage=stage,
            recoverable=False,
            details={"elapsed_seconds": elapsed_seconds},
        )


class ErrorHandler:
    """错误处理器"""

    def __init__(self):
        self.error_counts: dict[ErrorCategory, int] = {}
        self.fallback_enabled: bool = True

    def handle(self, error: Exception) -> tuple[bool, Optional[str]]:
        """处理异常

        Args:
            error: 异常对象

        Returns:
            (是否已恢复, 恢复建议)
        """
        if isinstance(error, DocMergeError):
            category = error.category
            self.error_counts[category] = self.error_counts.get(category, 0) + 1

            if error.recoverable:
                suggestion = self._get_suggestion(error)
                return True, suggestion
            else:
                return False, f"不可恢复错误: {error.message}"

        return False, f"未知错误: {str(error)}"

    def _get_suggestion(self, error: DocMergeError) -> str:
        """获取恢复建议"""
        if error.category == ErrorCategory.AI_PROVIDER:
            if error.retry_after:
                return f"请{error.retry_after}秒后重试"
            return "请检查API配置或网络连接"

        if error.category == ErrorCategory.EXTRACTION:
            return "请检查文档格式是否正确"

        if error.category == ErrorCategory.CONFIGURATION:
            return "请检查配置文件"

        return "请重试操作"

    def reset_counts(self) -> None:
        """重置错误计数"""
        self.error_counts.clear()

    def get_error_stats(self) -> dict:
        """获取错误统计"""
        return dict(self.error_counts)


def with_retry(max_retries: int = 3, delay: int = 1):
    """重试装饰器"""

    def decorator(func):
        async def wrapper(*args, **kwargs):
            handler = ErrorHandler()
            last_error = None

            for attempt in range(max_retries):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_error = e
                    recovered, suggestion = handler.handle(e)

                    if not recovered or attempt == max_retries - 1:
                        raise

                    await asyncio.sleep(delay * (attempt + 1))

            raise last_error

        return wrapper

    return decorator


import asyncio
