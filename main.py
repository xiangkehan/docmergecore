"""DocMerge 主API

简单的同步API接口
"""

import asyncio
from pathlib import Path
from typing import Optional

from docmergecore.config import SettingsManager
from docmergecore.core import PipelineOrchestrator
from docmergecore.models import MergedResult, OutputFormat, ProcessingConfig


class DocMerge:
    """DocMerge 主类

    提供简洁的同步API接口
    """

    def __init__(self, config_path: Optional[str] = None):
        """初始化DocMerge

        Args:
            config_path: 配置文件路径
        """
        self.settings_manager = SettingsManager()
        self.pipeline = PipelineOrchestrator()

    def merge(
        self,
        documents: list[str],
        output_format: str = "word",
        output_filename: Optional[str] = None,
        provider: str = "ollama",
    ) -> dict:
        """合并文档

        Args:
            documents: 文档路径列表
            output_format: 输出格式 (word/markdown)
            output_filename: 输出文件名
            provider: AI提供商 (ollama/deepseek)

        Returns:
            处理结果
        """
        config = self.settings_manager.load()
        config.output_format = OutputFormat(output_format)

        input_paths = [Path(doc) for doc in documents]
        output_path = Path(
            output_filename or self.pipeline.output_manager.generate_filename()
        )

        results = asyncio.run(self.pipeline.process(input_paths, output_path, config))

        return {
            "success": True,
            "results": results,
            "output_path": str(output_path),
            "output_format": output_format,
        }

    def merge_with_config(
        self,
        documents: list[str],
        config: ProcessingConfig,
        output_path: Path,
    ) -> list[MergedResult]:
        """使用配置合并文档

        Args:
            documents: 文档路径列表
            config: 处理配置
            output_path: 输出路径

        Returns:
            融合结果列表
        """
        input_paths = [Path(doc) for doc in documents]
        results = asyncio.run(self.pipeline.process(input_paths, output_path, config))
        return results


def create_docmerge(config_path: Optional[str] = None) -> DocMerge:
    """创建DocMerge实例

    Args:
        config_path: 配置文件路径

    Returns:
        DocMerge实例
    """
    return DocMerge(config_path)
