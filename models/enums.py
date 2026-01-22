"""数据类型枚举定义"""

from enum import Enum


class BlockType(Enum):
    """文档块类型"""

    HEADING = "heading"
    PARAGRAPH = "paragraph"
    IMAGE = "image"
    TABLE = "table"


class ProviderType(Enum):
    """AI提供商类型"""

    OLLAMA = "ollama"
    DEEPSEEK = "deepseek"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class OutputFormat(Enum):
    """输出格式"""

    WORD = "word"
    MARKDOWN = "markdown"
    PDF = "pdf"


class ProcessingStage(Enum):
    """处理阶段"""

    INIT = "init"
    EXTRACTION = "extraction"
    EMBEDDING = "embedding"
    SUMMARIZATION = "summarization"
    SPLIT_ANALYSIS = "split_analysis"
    DEDUPLICATION = "deduplication"
    MERGING = "merging"
    OUTPUT = "output"
    COMPLETED = "completed"
    FAILED = "failed"


class MergeType(Enum):
    """合并类型"""

    DEDUPLICATE = "deduplicate"
    MERGE = "merge"
    KEEP_SEPARATE = "keep_separate"
