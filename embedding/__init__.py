"""向量化模块 - 语义相似度计算"""

from .embedding import (
    SemanticGrouper,
    SentenceTransformerProvider,
    SimilarityCalculator,
)

__all__ = ["SentenceTransformerProvider", "SemanticGrouper", "SimilarityCalculator"]
