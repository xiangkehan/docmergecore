"""集成测试

端到端测试和性能测试
"""

import asyncio
import tempfile
import time
from pathlib import Path
from unittest.mock import AsyncMock, patch

import pytest

from docmergecore import DocMerge, create_docmerge
from docmergecore.core import PipelineOrchestrator
from docmergecore.embedding import SemanticGrouper, SentenceTransformerProvider
from docmergecore.extraction import StructureParser, WordExtractor
from docmergecore.models import (
    BlockType,
    Document,
    DocumentBlock,
    MergedResult,
    OutputFormat,
    ProcessingConfig,
    ProviderType,
)
from docmergecore.output import MarkdownExporter, OutputManager, WordExporter


class TestEndToEnd:
    """端到端测试"""

    def test_create_docmerge_instance(self):
        """测试创建DocMerge实例"""
        docmerge = create_docmerge()
        assert isinstance(docmerge, DocMerge)

    def test_processing_config_defaults(self):
        """测试默认配置"""
        config = ProcessingConfig()
        assert config.chunk_size == 3000
        assert config.output_format == OutputFormat.WORD
        assert config.language == "zh"

    def test_document_creation(self):
        """测试文档创建"""
        blocks = [
            DocumentBlock(
                block_id="b1",
                block_type=BlockType.HEADING,
                content="第一章 概述",
                formatting=None,
                source_doc="test.docx",
                position=None,
                heading_level=1,
            ),
            DocumentBlock(
                block_id="b2",
                block_type=BlockType.PARAGRAPH,
                content="这是测试内容",
                formatting=None,
                source_doc="test.docx",
                position=None,
            ),
        ]

        doc = Document(
            doc_id="d1",
            filename="test.docx",
            blocks=blocks,
            metadata=None,
            total_chars=20,
            total_pages=1,
            total_blocks=2,
        )

        assert doc.doc_id == "d1"
        assert len(doc.blocks) == 2
        assert doc.total_chars == 20

    def test_block_types(self):
        """测试块类型枚举"""
        assert BlockType.HEADING.value == "heading"
        assert BlockType.PARAGRAPH.value == "paragraph"
        assert BlockType.IMAGE.value == "image"
        assert BlockType.TABLE.value == "table"

    def test_output_formats(self):
        """测试输出格式枚举"""
        assert OutputFormat.WORD.value == "word"
        assert OutputFormat.MARKDOWN.value == "markdown"

    def test_provider_types(self):
        """测试提供商类型枚举"""
        assert ProviderType.OLLAMA.value == "ollama"
        assert ProviderType.DEEPSEEK.value == "deepseek"


class TestModuleIntegration:
    """模块集成测试"""

    def test_word_extraction_integration(self):
        """测试Word提取模块"""
        extractor = WordExtractor()
        assert extractor is not None
        assert hasattr(extractor, "extract")

    def test_structure_parser_integration(self):
        """测试结构解析模块"""
        parser = StructureParser()
        assert parser is not None
        assert hasattr(parser, "parse")

    def test_embedding_integration(self):
        """测试向量化模块"""
        provider = SentenceTransformerProvider()
        assert provider is not None
        assert hasattr(provider, "encode")

    def test_semantic_grouper_integration(self):
        """测试语义分组模块"""
        grouper = SemanticGrouper(SentenceTransformerProvider())
        assert grouper is not None

    def test_output_managers(self):
        """测试输出管理模块"""
        word_exporter = WordExporter()
        markdown_exporter = MarkdownExporter()
        output_manager = OutputManager()

        assert word_exporter is not None
        assert markdown_exporter is not None
        assert output_manager is not None

    def test_pipeline_orchestrator(self):
        """测试管道编排器"""
        orchestrator = PipelineOrchestrator()
        assert orchestrator is not None
        assert hasattr(orchestrator, "process")


class TestFileOperations:
    """文件操作测试"""

    def test_generate_filename(self):
        """测试文件名生成"""
        manager = OutputManager()
        filename = manager.generate_filename("test")
        assert filename.startswith("test_")
        assert ".docx" not in filename

    def test_export_to_markdown(self):
        """测试Markdown导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = MergedResult(
                result_id="r1",
                merged_content="# 测试标题\n\n测试内容",
                source_blocks=[],
                confidence_score=0.9,
                generation_model="test",
            )

            exporter = MarkdownExporter()
            output_path = Path(tmpdir) / "test.md"
            exporter.export_single(result, output_path)

            assert output_path.exists()
            content = output_path.read_text(encoding="utf-8")
            assert "测试标题" in content

    def test_export_to_word(self):
        """测试Word导出"""
        with tempfile.TemporaryDirectory() as tmpdir:
            result = MergedResult(
                result_id="r1",
                merged_content="# 测试标题\n测试内容",
                source_blocks=[],
                confidence_score=0.9,
                generation_model="test",
            )

            exporter = WordExporter()
            output_path = Path(tmpdir) / "test.docx"
            exporter.export_single(result, output_path)

            assert output_path.exists()


class TestMergedResult:
    """融合结果测试"""

    def test_create_merged_result(self):
        """测试创建融合结果"""
        result = MergedResult(
            result_id="r1",
            merged_content="融合后的内容",
            source_blocks=[],
            confidence_score=0.85,
            generation_model="deepseek",
        )

        assert result.result_id == "r1"
        assert result.confidence_score == 0.85
        assert result.generation_model == "deepseek"


class TestPerformance:
    """性能测试"""

    def test_embedding_speed(self):
        """测试向量化速度"""
        provider = SentenceTransformerProvider()

        texts = [f"测试文本 {i}" for i in range(10)]

        start = time.time()
        embeddings = provider.encode(texts)
        elapsed = time.time() - start

        assert embeddings.shape == (10, 384)
        assert elapsed < 5.0  # 应该在5秒内完成

    def test_similarity_calculation_speed(self):
        """测试相似度计算速度"""
        provider = SentenceTransformerProvider()

        vec1 = provider.encode_single("测试文本1")
        vec2 = provider.encode_single("测试文本2")

        start = time.time()
        for _ in range(100):
            provider.similarity(vec1, vec2)
        elapsed = time.time() - start

        assert elapsed < 1.0  # 100次计算应在1秒内完成

    def test_batch_embedding_efficiency(self):
        """测试批量向量化效率"""
        provider = SentenceTransformerProvider()

        texts = [f"批量测试文本 {i}" for i in range(50)]

        start = time.time()
        embeddings = provider.encode(texts)
        elapsed = time.time() - start

        assert embeddings.shape == (50, 384)
        assert elapsed < 10.0  # 50个文本应在10秒内完成


class TestErrorScenarios:
    """错误场景测试"""

    def test_empty_document_list(self):
        """测试空文档列表处理"""
        config = ProcessingConfig()
        orchestrator = PipelineOrchestrator()

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "output.docx"

            with pytest.raises(Exception):
                asyncio.run(
                    orchestrator.process(
                        input_paths=[],
                        output_path=output_path,
                        config=config,
                    )
                )

    def test_invalid_output_format(self):
        """测试无效输出格式"""
        with pytest.raises(ValueError):
            OutputFormat("invalid_format")


class TestProviderFactory:
    """提供商工厂测试"""

    def test_provider_registration(self):
        """测试提供商注册"""
        from docmergecore.providers import ProviderFactory, ProviderType

        assert ProviderFactory.is_registered(ProviderType.OLLAMA)
        assert ProviderFactory.is_registered(ProviderType.DEEPSEEK)

    def test_list_providers(self):
        """测试列出提供商"""
        from docmergecore.providers import ProviderFactory, ProviderType

        providers = ProviderFactory.list_registered()
        assert ProviderType.OLLAMA in providers
        assert ProviderType.DEEPSEEK in providers
