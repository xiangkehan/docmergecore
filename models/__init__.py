"""数据模型模块

提供文档处理所需的所有核心数据结构
"""

from .enums import BlockType, MergeType, OutputFormat, ProcessingStage, ProviderType
from .blocks import (
    Document,
    DocumentBlock,
    DocumentMetadata,
    FormattingMetadata,
    Position,
)
from .processing import (
    AIResponse,
    MergeCandidate,
    MergedResult,
    SemanticChunk,
    SplitPoint,
    TokenUsage,
)
from .job import ExportResult, ProcessingConfig, ProcessingJob, ProgressUpdate

__all__ = [
    # 枚举
    "BlockType",
    "MergeType",
    "OutputFormat",
    "ProcessingStage",
    "ProviderType",
    # 块数据
    "Document",
    "DocumentBlock",
    "DocumentMetadata",
    "FormattingMetadata",
    "Position",
    # 处理数据
    "AIResponse",
    "MergeCandidate",
    "MergedResult",
    "SemanticChunk",
    "SplitPoint",
    "TokenUsage",
    # 任务数据
    "ExportResult",
    "ProcessingConfig",
    "ProcessingJob",
    "ProgressUpdate",
]
