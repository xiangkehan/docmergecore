"""文档提取器

使用python-docx解析Word文档
"""

import uuid
from pathlib import Path
from typing import Optional

from docx import Document as DocxDocument
from docx.enum.text import WD_ALIGN_PARAGRAPH

from docmergecore.models import (
    BlockType,
    Document,
    DocumentBlock,
    DocumentMetadata,
    FormattingMetadata,
    Position,
)


class WordExtractor:
    """Word文档提取器

    从.docx文件中提取结构化内容
    """

    def __init__(self):
        self.temp_image_dir = Path("./temp_images")
        self.temp_image_dir.mkdir(exist_ok=True)

    def extract(self, file_path: Path) -> Document:
        """提取文档内容

        Args:
            file_path: Word文件路径

        Returns:
            Document对象
        """
        docx = DocxDocument(str(file_path))

        doc_id = str(uuid.uuid4())
        blocks = []
        total_chars = 0
        block_index = 0

        for para in docx.paragraphs:
            text = para.text.strip()
            if not text:
                continue

            block_type, heading_level = self._detect_block_type(para)
            formatting = self._extract_formatting(para)

            block = DocumentBlock(
                block_id=f"{doc_id}_b{block_index}",
                block_type=block_type,
                content=text,
                formatting=formatting,
                source_doc=str(file_path),
                position=Position(),
                heading_level=heading_level,
            )

            blocks.append(block)
            total_chars += len(text)
            block_index += 1

        for table in docx.tables:
            table_data = []
            for row in table.rows:
                row_data = []
                for cell in row.cells:
                    row_data.append(cell.text.strip())
                table_data.append(row_data)

            if any(cell for row in table_data for cell in row):
                block = DocumentBlock(
                    block_id=f"{doc_id}_b{block_index}",
                    block_type=BlockType.TABLE,
                    content=str(table_data),
                    formatting=FormattingMetadata(),
                    source_doc=str(file_path),
                    position=Position(),
                    table_data=table_data,
                )
                blocks.append(block)
                block_index += 1

        doc = Document(
            doc_id=doc_id,
            filename=file_path.name,
            blocks=blocks,
            metadata=DocumentMetadata(),
            total_chars=total_chars,
            total_pages=0,
            total_blocks=len(blocks),
        )

        return doc

    def _detect_block_type(self, para) -> tuple[BlockType, Optional[int]]:
        """检测段落类型和标题级别

        Args:
            para: docx段落对象

        Returns:
            (BlockType, heading_level)
        """
        style_name = para.style.name if para.style else ""

        if style_name.startswith("Heading"):
            level = (
                int(style_name.replace("Heading", ""))
                if style_name[8:].isdigit()
                else 1
            )
            return BlockType.HEADING, level

        if style_name.startswith("Title"):
            return BlockType.HEADING, 0

        first_line = para.text.strip()[:100]

        import re

        heading_patterns = [
            (r"^#{1,6}\s+", 1),
            (r"^\d+\.\d+\.?\s*", 1),
            (r"^[ⅣⅤⅥⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+\.\s*", 1),
            (r"^[（\(]?\d+[）\)]?\s", 1),
        ]

        for pattern, level in heading_patterns:
            if re.match(pattern, first_line):
                return BlockType.HEADING, level

        return BlockType.PARAGRAPH, None

    def _extract_formatting(self, para) -> FormattingMetadata:
        """提取段落格式信息

        Args:
            para: docx段落对象

        Returns:
            FormattingMetadata对象
        """
        fmt = FormattingMetadata()

        if para.paragraph_format:
            alignment = para.paragraph_format.alignment
            if alignment == WD_ALIGN_PARAGRAPH.CENTER:
                fmt.alignment = "center"
            elif alignment == WD_ALIGN_PARAGRAPH.RIGHT:
                fmt.alignment = "right"
            elif alignment == WD_ALIGN_PARAGRAPH.JUSTIFY:
                fmt.alignment = "justify"

        for run in para.runs:
            if run.bold:
                fmt.bold = True
            if run.italic:
                fmt.italic = True
            if run.underline:
                fmt.underline = True

            if run.font.size:
                fmt.font_size = int(run.font.size.pt)

            if run.font.name:
                fmt.font_name = run.font.name

        return fmt

    def extract_images(self, file_path: Path) -> list[dict]:
        """提取文档中的图片

        Args:
            file_path: Word文件路径

        Returns:
            图片信息列表
        """
        docx = DocxDocument(str(file_path))
        images = []

        for i, rel in enumerate(docx.part.rels.values()):
            if "image" in rel.target_ref:
                image_data = docx.part.rels[rel.id].target_part
                image_path = self.temp_image_dir / f"{file_path.stem}_image_{i}.png"

                with open(image_path, "wb") as f:
                    f.write(image_data.blob)

                images.append(
                    {
                        "path": str(image_path),
                        "filename": image_path.name,
                        "inline_id": rel.id,
                    }
                )

        return images


class StructureParser:
    """结构解析器

    解析文档块结构，构建层级关系
    """

    def parse(self, document: Document) -> list[dict]:
        """解析文档结构

        Args:
            document: Document对象

        Returns:
            结构化段落列表
        """
        structure = []
        current_section = None

        for block in document.blocks:
            if block.block_type == BlockType.HEADING:
                if current_section:
                    structure.append(current_section)

                current_section = {
                    "heading": block.content,
                    "level": block.heading_level or 1,
                    "blocks": [block],
                }
            else:
                if current_section:
                    current_section["blocks"].append(block)
                else:
                    current_section = {
                        "heading": "",
                        "level": 0,
                        "blocks": [block],
                    }

        if current_section:
            structure.append(current_section)

        return structure

    def group_by_semantics(
        self, document: Document, max_chars: int = 3000
    ) -> list[list]:
        """按语义将块分组

        Args:
            document: Document对象
            max_chars: 每组最大字符数

        Returns:
            分组后的块列表
        """
        groups = []
        current_group = []
        current_chars = 0

        for block in document.blocks:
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
