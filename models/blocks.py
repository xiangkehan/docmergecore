"""文档块数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .enums import BlockType


@dataclass
class FormattingMetadata:
    """格式元数据"""

    bold: bool = False
    italic: bool = False
    underline: bool = False
    font_size: Optional[int] = None
    font_name: Optional[str] = None
    alignment: Optional[str] = None


@dataclass
class Position:
    """位置信息"""

    page: int = 0
    line_start: int = 0
    line_end: int = 0
    char_offset: int = 0


@dataclass
class DocumentBlock:
    """文档块

    代表文档中的最小内容单元
    """

    block_id: str
    block_type: BlockType
    content: str
    formatting: FormattingMetadata
    source_doc: str
    position: Position
    heading_level: Optional[int] = None
    embedding: Optional[list] = None
    summary: Optional[str] = None
    image_path: Optional[Path] = None
    table_data: Optional[list] = None


@dataclass
class DocumentMetadata:
    """文档元数据"""

    author: Optional[str] = None
    created_at: Optional[datetime] = None
    modified_at: Optional[datetime] = None
    title: Optional[str] = None
    subject: Optional[str] = None
    comments: Optional[str] = None


@dataclass
class Document:
    """文档

    代表一个完整的源文档
    """

    doc_id: str
    filename: str
    blocks: list[DocumentBlock]
    metadata: DocumentMetadata
    total_chars: int = 0
    total_pages: int = 0
    total_blocks: int = 0
