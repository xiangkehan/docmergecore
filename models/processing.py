"""处理过程数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .enums import MergeType, ProcessingStage


@dataclass
class TokenUsage:
    """Token使用统计"""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


@dataclass
class AIResponse:
    """AI响应"""

    content: str
    model: str
    usage: TokenUsage
    latency_ms: int = 0


@dataclass
class SemanticChunk:
    """语义块

    按语义分组的文档块集合
    """

    chunk_id: str
    blocks: list
    combined_text: str
    embedding: Optional[list] = None
    summary: str = ""


@dataclass
class MergeCandidate:
    """合并候选

    可能是重复内容的块组合
    """

    candidate_id: str
    source_blocks: list
    similarity_score: float
    suggested_merge_type: MergeType


@dataclass
class MergedResult:
    """融合结果

    融合后的内容块
    """

    result_id: str
    merged_content: str
    source_blocks: list
    confidence_score: float
    generation_model: str
    formatting: Optional[dict] = None


@dataclass
class SplitPoint:
    """分割点

    AI判断的文档分割位置
    """

    position: int
    before_block_id: str
    after_block_id: str
    confidence: float
    reasoning: str
