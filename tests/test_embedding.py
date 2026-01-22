"""向量化模块测试"""

import numpy as np
import pytest

from docmergecore.embedding import (
    SemanticGrouper,
    SentenceTransformerProvider,
    SimilarityCalculator,
)
from docmergecore.models import BlockType, Document, DocumentBlock


class TestSentenceTransformerProvider:
    """SentenceTransformer提供商测试"""

    def test_init_default_model(self):
        provider = SentenceTransformerProvider()
        assert provider.model_name == "all-MiniLM-L6-v2"

    def test_init_custom_model(self):
        provider = SentenceTransformerProvider("paraphrase-multilingual")
        assert provider.model_name == "paraphrase-multilingual"

    def test_similarity_calculation(self):
        provider = SentenceTransformerProvider()

        vec1 = np.array([1.0, 0.0, 0.0])
        vec2 = np.array([1.0, 0.0, 0.0])
        vec3 = np.array([0.0, 1.0, 0.0])

        sim_same = provider.similarity(vec1, vec2)
        sim_diff = provider.similarity(vec1, vec3)

        assert sim_same == pytest.approx(1.0, rel=1e-5)
        assert sim_diff == pytest.approx(0.0, abs=1e-5)

    def test_batch_similarity(self):
        provider = SentenceTransformerProvider()

        query = np.array([1.0, 0.0, 0.0])
        targets = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.5, 0.5, 0.0]])

        similarities = provider.batch_similarity(query, targets)

        assert len(similarities) == 3
        assert similarities[0] == pytest.approx(1.0, rel=1e-5)
        assert similarities[1] == pytest.approx(0.0, abs=1e-5)


class TestSemanticGrouper:
    """语义分组器测试"""

    def test_group_empty(self):
        provider = SentenceTransformerProvider()
        grouper = SemanticGrouper(provider)

        groups = grouper.group([])
        assert groups == []

    def test_group_single_block(self):
        provider = SentenceTransformerProvider()
        grouper = SemanticGrouper(provider)

        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="测试内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        groups = grouper.group([block], max_chars=100)
        assert len(groups) == 1
        assert len(groups[0]) == 1

    def test_group_multiple_blocks(self):
        provider = SentenceTransformerProvider()
        grouper = SemanticGrouper(provider)

        blocks = [
            DocumentBlock(
                block_id=f"b{i}",
                block_type=BlockType.PARAGRAPH,
                content=f"内容{i}" * 50,
                formatting=None,
                source_doc="test.docx",
                position=None,
            )
            for i in range(5)
        ]

        groups = grouper.group(blocks, max_chars=200)
        assert len(groups) >= 1


class TestSimilarityCalculator:
    """相似度计算器测试"""

    def test_cosine_similarity(self):
        provider = SentenceTransformerProvider()
        calculator = SimilarityCalculator(provider)

        vec1 = np.array([1.0, 0.0])
        vec2 = np.array([0.0, 1.0])

        similarity = calculator.cosine_similarity(vec1, vec2)
        assert similarity == pytest.approx(0.0, abs=1e-5)

    def test_euclidean_distance(self):
        provider = SentenceTransformerProvider()
        calculator = SimilarityCalculator(provider)

        vec1 = np.array([0.0, 0.0])
        vec2 = np.array([3.0, 4.0])

        distance = calculator.euclidean_distance(vec1, vec2)
        assert distance == pytest.approx(5.0, rel=1e-5)

    def test_manhattan_distance(self):
        provider = SentenceTransformerProvider()
        calculator = SimilarityCalculator(provider)

        vec1 = np.array([0.0, 0.0])
        vec2 = np.array([3.0, 4.0])

        distance = calculator.manhattan_distance(vec1, vec2)
        assert distance == pytest.approx(7.0, rel=1e-5)

    def test_document_similarity_centroid(self):
        provider = SentenceTransformerProvider()
        calculator = SimilarityCalculator(provider)

        blocks1 = [
            DocumentBlock(
                block_id="b1",
                block_type=BlockType.PARAGRAPH,
                content="这是第一个文档的内容",
                formatting=None,
                source_doc="doc1.docx",
                position=None,
            ),
        ]

        blocks2 = [
            DocumentBlock(
                block_id="b2",
                block_type=BlockType.PARAGRAPH,
                content="这是第二个文档的内容",
                formatting=None,
                source_doc="doc2.docx",
                position=None,
            ),
        ]

        doc1 = Document(
            doc_id="d1",
            filename="doc1.docx",
            blocks=blocks1,
            metadata=None,
        )

        doc2 = Document(
            doc_id="d2",
            filename="doc2.docx",
            blocks=blocks2,
            metadata=None,
        )

        similarity = calculator.document_similarity(doc1, doc2, method="centroid")
        assert 0.0 <= similarity <= 1.0

    def test_document_similarity_empty(self):
        provider = SentenceTransformerProvider()
        calculator = SimilarityCalculator(provider)

        doc1 = Document(
            doc_id="d1",
            filename="doc1.docx",
            blocks=[],
            metadata=None,
        )

        doc2 = Document(
            doc_id="d2",
            filename="doc2.docx",
            blocks=[],
            metadata=None,
        )

        similarity = calculator.document_similarity(doc1, doc2)
        assert similarity == 0.0
