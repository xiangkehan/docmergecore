"""核心模块测试"""

import pytest

from docmergecore.core import (
    AIProviderError,
    ConfigurationError,
    DocMergeError,
    ErrorCategory,
    ErrorHandler,
    ExtractionError,
    TimeoutError,
    ValidationError,
)


class TestErrorCategory:
    """错误类别测试"""

    def test_error_categories(self):
        assert ErrorCategory.EXTRACTION.value == "extraction"
        assert ErrorCategory.AI_PROVIDER.value == "ai_provider"
        assert ErrorCategory.CONFIGURATION.value == "configuration"


class TestDocMergeError:
    """DocMerge异常基类测试"""

    def test_create_basic_error(self):
        error = DocMergeError("测试错误")
        assert error.message == "测试错误"
        assert error.category == ErrorCategory.UNKNOWN
        assert error.recoverable is True

    def test_create_recoverable_error(self):
        error = DocMergeError("可恢复错误", recoverable=True)
        assert error.recoverable is True

    def test_create_unrecoverable_error(self):
        error = DocMergeError("不可恢复错误", recoverable=False)
        assert error.recoverable is False

    def test_error_str(self):
        error = DocMergeError("测试错误", category=ErrorCategory.EXTRACTION)
        assert "extraction" in str(error)


class TestExtractionError:
    """文档提取异常测试"""

    def test_create_extraction_error(self):
        error = ExtractionError("无法解析文档", file_path="test.docx")
        assert error.category == ErrorCategory.EXTRACTION
        assert error.stage.value == "extraction"
        assert error.details["file_path"] == "test.docx"


class TestAIProviderError:
    """AI服务异常测试"""

    def test_create_ai_error(self):
        error = AIProviderError("API调用失败", provider="deepseek")
        assert error.category == ErrorCategory.AI_PROVIDER
        assert error.details["provider"] == "deepseek"

    def test_ai_error_with_retry(self):
        error = AIProviderError("API限流", provider="deepseek", retry_after=60)
        assert error.retry_after == 60


class TestConfigurationError:
    """配置异常测试"""

    def test_create_config_error(self):
        error = ConfigurationError("配置缺失", config_key="api_key")
        assert error.category == ErrorCategory.CONFIGURATION
        assert error.details["config_key"] == "api_key"


class TestValidationError:
    """验证异常测试"""

    def test_create_validation_error(self):
        error = ValidationError("参数无效", field="document_path")
        assert error.category == ErrorCategory.VALIDATION
        assert error.details["field"] == "document_path"


class TestTimeoutError:
    """超时异常测试"""

    def test_create_timeout_error(self):
        error = TimeoutError(
            message="处理超时",
            stage="embedding",
            elapsed_seconds=120.0,
        )
        assert error.category == ErrorCategory.UNKNOWN
        assert error.details["elapsed_seconds"] == 120.0


class TestErrorHandler:
    """错误处理器测试"""

    def test_handle_recoverable_error(self):
        handler = ErrorHandler()
        error = AIProviderError("临时失败", provider="deepseek")

        recovered, suggestion = handler.handle(error)
        assert recovered is True
        assert suggestion is not None

    def test_handle_unrecoverable_error(self):
        handler = ErrorHandler()
        error = ConfigurationError("配置错误")

        recovered, suggestion = handler.handle(error)
        assert recovered is False

    def test_error_counts(self):
        handler = ErrorHandler()
        error1 = AIProviderError("失败1", provider="deepseek")
        error2 = AIProviderError("失败2", provider="deepseek")

        handler.handle(error1)
        handler.handle(error2)

        stats = handler.get_error_stats()
        assert stats[ErrorCategory.AI_PROVIDER] == 2

    def test_reset_counts(self):
        handler = ErrorHandler()
        error = AIProviderError("失败", provider="deepseek")
        handler.handle(error)

        handler.reset_counts()
        stats = handler.get_error_stats()
        assert len(stats) == 0


class TestWithRetry:
    """重试装饰器测试"""

    @pytest.mark.asyncio
    async def test_successful_function(self):
        call_count = 0

        @with_retry(max_retries=2, delay=0)
        async def successful_func():
            nonlocal call_count
            call_count += 1
            return "成功"

        result = await successful_func()
        assert result == "成功"
        assert call_count == 1

    @pytest.mark.asyncio
    async def test_retry_on_error(self):
        call_count = 0

        @with_retry(max_retries=2, delay=0)
        async def retry_func():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise AIProviderError("临时失败", provider="test")
            return "成功"

        result = await retry_func()
        assert result == "成功"
        assert call_count == 2
