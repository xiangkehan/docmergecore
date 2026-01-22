"""DocMergeCore - 文档去重融合核心库

本库提供文档语义去重和智能融合能力，支持：
- Word文档内容提取
- 语义相似度计算
- AI智能分割和融合
- 多格式导出
"""

__version__ = "0.1.0"

from .main import DocMerge, create_docmerge
from .models import (
    BlockType,
    Document,
    DocumentBlock,
    MergedResult,
    OutputFormat,
    ProcessingConfig,
    ProcessingJob,
    ProviderType,
)

__all__ = [
    "create_docmerge",
    "DocMerge",
    # 枚举
    "BlockType",
    "OutputFormat",
    "ProviderType",
    # 数据类
    "Document",
    "DocumentBlock",
    "MergedResult",
    "ProcessingConfig",
    "ProcessingJob",
]
