"""向量化模块

提供语义向量生成和相似度计算
"""

from typing import Optional

import numpy as np
from sentence_transformers import SentenceTransformer

from docmergecore.models import Document, DocumentBlock


class SentenceTransformerProvider:
    """SentenceTransformer向量化提供商

    使用预训练模型生成文本语义向量
    """

    DEFAULT_MODEL = "all-MiniLM-L6-v2"

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or self.DEFAULT_MODEL
        self._model: Optional[SentenceTransformer] = None

    def load_model(self) -> SentenceTransformer:
        """加载模型"""
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def encode(self, texts: list[str]) -> np.ndarray:
        """编码文本为向量

        Args:
            texts: 文本列表

        Returns:
            向量矩阵
        """
        model = self.load_model()
        embeddings = model.encode(texts, convert_to_numpy=True)
        return embeddings

    def encode_single(self, text: str) -> np.ndarray:
        """编码单个文本

        Args:
            text: 文本

        Returns:
            向量
        """
        embeddings = self.encode([text])
        return embeddings[0]

    def similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算两个向量的余弦相似度

        Args:
            vec1: 向量1
            vec2: 向量2

        Returns:
            相似度 (0-1)
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    def batch_similarity(
        self,
        query_vec: np.ndarray,
        target_vecs: np.ndarray,
    ) -> list[float]:
        """批量计算相似度

        Args:
            query_vec: 查询向量
            target_vecs: 目标向量矩阵

        Returns:
            相似度列表
        """
        similarities = []
        for target_vec in target_vecs:
            sim = self.similarity(query_vec, target_vec)
            similarities.append(sim)
        return similarities


class SemanticGrouper:
    """语义分组器

    按语义将文档块分组
    """

    def __init__(self, provider: SentenceTransformerProvider):
        self.provider = provider

    def group(
        self,
        blocks: list[DocumentBlock],
        max_chars: int = 3000,
        overlap_chars: int = 200,
    ) -> list[list[DocumentBlock]]:
        """按语义分组

        Args:
            blocks: 文档块列表
            max_chars: 每组最大字符数
            overlap_chars: 组间重叠字符数

        Returns:
            分组后的块列表
        """
        if not blocks:
            return []

        groups = []
        current_group = []
        current_chars = 0

        for block in blocks:
            block_chars = len(block.content)

            if current_chars + block_chars > max_chars and current_group:
                groups.append(current_group)
                current_group = [block]
                current_chars = block_chars
            else:
                current_group.append(block)
                current_chars += block_chars

        if current_group:
            groups.append(current_group)

        return groups

    def group_with_embeddings(
        self,
        blocks: list[DocumentBlock],
        similarity_threshold: float = 0.8,
    ) -> list[list[DocumentBlock]]:
        """使用向量相似度智能分组

        Args:
            blocks: 文档块列表
            similarity_threshold: 相似度阈值

        Returns:
            分组后的块列表
        """
        if not blocks:
            return []

        texts = [block.content for block in blocks]
        embeddings = self.provider.encode(texts)

        groups = []
        current_group = []
        current_centroid = None

        for i, (block, embedding) in enumerate(zip(blocks, embeddings)):
            if current_centroid is None:
                current_group = [block]
                current_centroid = embedding
            else:
                similarity = self.provider.similarity(current_centroid, embedding)

                if similarity >= similarity_threshold:
                    current_group.append(block)
                    current_centroid = (
                        current_centroid * (len(current_group) - 1) + embedding
                    ) / len(current_group)
                else:
                    groups.append(current_group)
                    current_group = [block]
                    current_centroid = embedding

        if current_group:
            groups.append(current_group)

        return groups


class SimilarityCalculator:
    """相似度计算器

    提供多种相似度计算方法
    """

    def __init__(self, provider: SentenceTransformerProvider):
        self.provider = provider

    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """余弦相似度"""
        return self.provider.similarity(vec1, vec2)

    def euclidean_distance(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """欧几里得距离"""
        return float(np.linalg.norm(vec1 - vec2))

    def manhattan_distance(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """曼哈顿距离"""
        return float(np.sum(np.abs(vec1 - vec2)))

    def document_similarity(
        self,
        doc1: Document,
        doc2: Document,
        method: str = "centroid",
    ) -> float:
        """计算两个文档的相似度

        Args:
            doc1: 文档1
            doc2: 文档2
            method: 计算方法 (centroid, average, max)

        Returns:
            相似度 (0-1)
        """
        texts1 = [block.content for block in doc1.blocks if block.content]
        texts2 = [block.content for block in doc2.blocks if block.content]

        if not texts1 or not texts2:
            return 0.0

        embeddings1 = self.provider.encode(texts1)
        embeddings2 = self.provider.encode(texts2)

        if method == "centroid":
            centroid1 = np.mean(embeddings1, axis=0)
            centroid2 = np.mean(embeddings2, axis=0)
            return self.provider.similarity(centroid1, centroid2)

        elif method == "average":
            similarities = []
            for emb1 in embeddings1:
                sims = self.provider.batch_similarity(emb1, embeddings2)
                similarities.append(max(sims))
            return float(np.mean(similarities))

        elif method == "max":
            max_sim = 0.0
            for emb1 in embeddings1:
                sims = self.provider.batch_similarity(emb1, embeddings2)
                max_sim = max(max_sim, max(sims))
            return max_sim

        return 0.0
