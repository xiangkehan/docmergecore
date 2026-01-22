"""数据模型单元测试"""

from datetime import datetime
from pathlib import Path

import pytest

from docmergecore.models import (
    BlockType,
    Document,
    DocumentBlock,
    DocumentMetadata,
    FormattingMetadata,
    MergeType,
    OutputFormat,
    Position,
    ProcessingConfig,
    ProcessingJob,
    ProcessingStage,
    ProviderType,
    TokenUsage,
)


class TestEnums:
    """枚举测试"""

    def test_block_type_values(self):
        assert BlockType.HEADING.value == "heading"
        assert BlockType.PARAGRAPH.value == "paragraph"
        assert BlockType.IMAGE.value == "image"
        assert BlockType.TABLE.value == "table"

    def test_provider_type_values(self):
        assert ProviderType.OLLAMA.value == "ollama"
        assert ProviderType.DEEPSEEK.value == "deepseek"
        assert ProviderType.OPENAI.value == "openai"
        assert ProviderType.ANTHROPIC.value == "anthropic"

    def test_output_format_values(self):
        assert OutputFormat.WORD.value == "word"
        assert OutputFormat.MARKDOWN.value == "markdown"
        assert OutputFormat.PDF.value == "pdf"

    def test_processing_stage_values(self):
        assert ProcessingStage.INIT.value == "init"
        assert ProcessingStage.EXTRACTION.value == "extraction"
        assert ProcessingStage.COMPLETED.value == "completed"


class TestFormattingMetadata:
    """格式元数据测试"""

    def test_default_values(self):
        fmt = FormattingMetadata()
        assert fmt.bold is False
        assert fmt.italic is False
        assert fmt.underline is False
        assert fmt.font_size is None

    def test_with_values(self):
        fmt = FormattingMetadata(
            bold=True,
            italic=True,
            font_size=14,
            font_name="宋体",
        )
        assert fmt.bold is True
        assert fmt.font_size == 14


class TestPosition:
    """位置信息测试"""

    def test_default_values(self):
        pos = Position()
        assert pos.page == 0
        assert pos.line_start == 0
        assert pos.line_end == 0

    def test_with_values(self):
        pos = Position(page=3, line_start=10, line_end=15)
        assert pos.page == 3
        assert pos.line_start == 10


class TestDocumentBlock:
    """文档块测试"""

    def test_create_basic_block(self):
        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="测试段落内容",
            formatting=FormattingMetadata(),
            source_doc="doc1.docx",
            position=Position(page=1, line_start=5),
        )
        assert block.block_id == "b1"
        assert block.block_type == BlockType.PARAGRAPH
        assert block.content == "测试段落内容"

    def test_create_heading_block(self):
        block = DocumentBlock(
            block_id="b2",
            block_type=BlockType.HEADING,
            content="第一章 概述",
            formatting=FormattingMetadata(),
            source_doc="doc1.docx",
            position=Position(page=1, line_start=1),
            heading_level=1,
        )
        assert block.heading_level == 1


class TestDocument:
    """文档测试"""

    def test_create_document(self):
        blocks = [
            DocumentBlock(
                block_id="b1",
                block_type=BlockType.HEADING,
                content="标题",
                formatting=FormattingMetadata(),
                source_doc="doc1.docx",
                position=Position(),
            ),
        ]
        doc = Document(
            doc_id="d1",
            filename="doc1.docx",
            blocks=blocks,
            metadata=DocumentMetadata(),
            total_chars=100,
            total_pages=1,
            total_blocks=1,
        )
        assert doc.doc_id == "d1"
        assert len(doc.blocks) == 1
        assert doc.total_chars == 100


class TestProcessingConfig:
    """处理配置测试"""

    def test_default_values(self):
        config = ProcessingConfig()
        assert config.chunk_size == 3000
        assert config.chunk_overlap == 200
        assert config.output_format == OutputFormat.WORD
        assert config.language == "zh"

    def test_custom_values(self):
        config = ProcessingConfig(
            chunk_size=5000,
            output_format=OutputFormat.MARKDOWN,
            language="en",
        )
        assert config.chunk_size == 5000
        assert config.output_format == OutputFormat.MARKDOWN


class TestProcessingJob:
    """处理任务测试"""

    def test_create_job(self):
        job = ProcessingJob(
            job_id="job1",
            input_docs=[Path("doc1.docx"), Path("doc2.docx")],
            config=ProcessingConfig(),
        )
        assert job.job_id == "job1"
        assert job.stage == ProcessingStage.INIT
        assert job.progress == 0.0
        assert len(job.input_docs) == 2


class TestTokenUsage:
    """Token使用统计测试"""

    def test_default_values(self):
        usage = TokenUsage()
        assert usage.prompt_tokens == 0
        assert usage.completion_tokens == 0

    def test_with_values(self):
        usage = TokenUsage(
            prompt_tokens=1000,
            completion_tokens=500,
            total_tokens=1500,
        )
        assert usage.total_tokens == 1500
