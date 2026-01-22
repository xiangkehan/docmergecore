"""提取模块测试"""

from pathlib import Path

import pytest

from docmergecore.extraction import StructureParser, WordExtractor
from docmergecore.models import BlockType, Document, DocumentBlock


class TestWordExtractor:
    """Word提取器测试"""

    def test_init(self):
        extractor = WordExtractor()
        assert extractor.temp_image_dir.exists()

    def test_detect_heading_from_style(self):
        extractor = WordExtractor()

        class MockStyle:
            def __init__(self, name):
                self.name = name

        class MockPara:
            def __init__(self, style_name, text):
                self.style = MockStyle(style_name) if style_name else None
                self.text = text
                self.runs = []
                self.paragraph_format = None

        para = MockPara("Heading 1", "第一章 概述")
        block_type, level = extractor._detect_block_type(para)
        assert block_type == BlockType.HEADING
        assert level == 1

    def test_detect_paragraph(self):
        extractor = WordExtractor()

        class MockStyle:
            def __init__(self, name):
                self.name = name

        class MockPara:
            def __init__(self, style_name, text):
                self.style = MockStyle(style_name) if style_name else None
                self.text = text
                self.runs = []
                self.paragraph_format = None

        para = MockStyle(None)
        para.text = "这是一个普通段落内容"
        block_type, level = extractor._detect_block_type(para)
        assert block_type == BlockType.PARAGRAPH


class TestStructureParser:
    """结构解析器测试"""

    def test_parse_empty_document(self):
        parser = StructureParser()
        doc = Document(
            doc_id="d1",
            filename="test.docx",
            blocks=[],
            metadata=None,
        )
        result = parser.parse(doc)
        assert result == []

    def test_parse_single_paragraph(self):
        parser = StructureParser()
        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="测试内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )
        doc = Document(
            doc_id="d1",
            filename="test.docx",
            blocks=[block],
            metadata=None,
        )
        result = parser.parse(doc)
        assert len(result) == 1
        assert result[0]["heading"] == ""
        assert result[0]["level"] == 0
        assert len(result[0]["blocks"]) == 1

    def test_parse_with_headings(self):
        parser = StructureParser()

        heading_block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.HEADING,
            content="第一章 概述",
            formatting=None,
            source_doc="test.docx",
            position=None,
            heading_level=1,
        )

        para_block = DocumentBlock(
            block_id="b2",
            block_type=BlockType.PARAGRAPH,
            content="概述内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        doc = Document(
            doc_id="d1",
            filename="test.docx",
            blocks=[heading_block, para_block],
            metadata=None,
        )

        result = parser.parse(doc)
        assert len(result) == 1
        assert result[0]["heading"] == "第一章 概述"
        assert result[0]["level"] == 1
        assert len(result[0]["blocks"]) == 2

    def test_group_by_semantics(self):
        parser = StructureParser()

        blocks = [
            DocumentBlock(
                block_id=f"b{i}",
                block_type=BlockType.PARAGRAPH,
                content=f"内容{i}" * 100,
                formatting=None,
                source_doc="test.docx",
                position=None,
            )
            for i in range(5)
        ]

        doc = Document(
            doc_id="d1",
            filename="test.docx",
            blocks=blocks,
            metadata=None,
        )

        groups = parser.group_by_semantics(doc, max_chars=500)
        assert len(groups) > 1
