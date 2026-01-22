"""去重模块

智能识别和去除重复内容
"""

from typing import Optional

from docmergecore.embedding import SimilarityCalculator, SentenceTransformerProvider
from docmergecore.models import BlockType, DocumentBlock, MergeCandidate, MergeType


class DeduplicationEngine:
    """去重引擎

    基于语义相似度识别重复内容
    """

    def __init__(
        self,
        similarity_calculator: Optional[SimilarityCalculator] = None,
        threshold: float = 0.85,
    ):
        self.similarity_calculator = similarity_calculator or SimilarityCalculator(
            SentenceTransformerProvider()
        )
        self.threshold = threshold

    def find_duplicates(
        self,
        blocks: list[DocumentBlock],
    ) -> list[MergeCandidate]:
        """查找重复内容

        Args:
            blocks: 文档块列表

        Returns:
            合并候选列表
        """
        candidates = []
        processed = set()

        for i, block in enumerate(blocks):
            if i in processed:
                continue

            similar_blocks = [block]
            processed.add(i)

            for j in range(i + 1, len(blocks)):
                if j in processed:
                    continue

                if self._is_similar(block, blocks[j]):
                    similar_blocks.append(blocks[j])
                    processed.add(j)

            if len(similar_blocks) > 1:
                candidate = MergeCandidate(
                    candidate_id=f"candidate_{len(candidates)}",
                    source_blocks=similar_blocks,
                    similarity_score=self._calculate_group_similarity(similar_blocks),
                    suggested_merge_type=self._determine_merge_type(similar_blocks),
                )
                candidates.append(candidate)

        return candidates

    def _is_similar(self, block1: DocumentBlock, block2: DocumentBlock) -> bool:
        """判断两个块是否相似"""
        if not block1.embedding or not block2.embedding:
            return False

        similarity = self.similarity_calculator.cosine_similarity(
            block1.embedding, block2.embedding
        )
        return similarity >= self.threshold

    def _calculate_group_similarity(self, blocks: list[DocumentBlock]) -> float:
        """计算组的平均相似度"""
        if len(blocks) < 2:
            return 1.0

        similarities = []
        for i in range(len(blocks)):
            for j in range(i + 1, len(blocks)):
                if blocks[i].embedding and blocks[j].embedding:
                    sim = self.similarity_calculator.cosine_similarity(
                        blocks[i].embedding, blocks[j].embedding
                    )
                    similarities.append(sim)

        if not similarities:
            return 0.5
        return sum(similarities) / len(similarities)

    def _determine_merge_type(self, blocks: list[DocumentBlock]) -> MergeType:
        """确定合并类型"""
        if len(blocks) < 2:
            return MergeType.KEEP_SEPARATE

        unique_contents = set()
        for block in blocks:
            clean_content = block.content.strip()
            unique_contents.add(clean_content)

        if len(unique_contents) == 1:
            return MergeType.DEDUPLICATE

        return MergeType.MERGE

    def set_threshold(self, threshold: float) -> None:
        """设置相似度阈值"""
        self.threshold = max(0.0, min(1.0, threshold))
