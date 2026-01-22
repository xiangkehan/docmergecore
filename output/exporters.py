"""输出模块

支持多种格式的文档导出
"""

from datetime import datetime
from pathlib import Path
from typing import Optional

from docx import Document as DocxDocument
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from docmergecore.models import MergedResult, OutputFormat


class FormatPreserver:
    """格式保留器

    保持原始文档的格式信息
    """

    def __init__(self):
        pass

    def apply_formatting(self, docx_doc: DocxDocument, formatting: dict) -> None:
        """应用格式到文档"""
        pass


class WordExporter:
    """Word文档导出器"""

    def export(
        self,
        results: list[MergedResult],
        output_path: Path,
        title: Optional[str] = None,
    ) -> None:
        """导出为Word文档

        Args:
            results: 融合结果列表
            output_path: 输出路径
            title: 文档标题
        """
        doc = DocxDocument()

        if title:
            title_para = doc.add_heading(title, 0)
            title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

        for result in results:
            for line in result.merged_content.split("\n"):
                if line.startswith("#"):
                    level = line.count("#")
                    text = line.lstrip("# ").strip()
                    doc.add_heading(text, level if level <= 9 else 9)
                elif line.strip():
                    para = doc.add_paragraph(line)
                    if result.formatting:
                        if "bold" in result.formatting and result.formatting["bold"]:
                            for run in para.runs:
                                run.bold = True

        doc.save(str(output_path))

    def export_single(self, result: MergedResult, output_path: Path) -> None:
        """导出单个结果"""
        self.export([result], output_path)


class MarkdownExporter:
    """Markdown导出器"""

    def export(
        self,
        results: list[MergedResult],
        output_path: Path,
        title: Optional[str] = None,
    ) -> None:
        """导出为Markdown

        Args:
            results: 融合结果列表
            output_path: 输出路径
            title: 文档标题
        """
        lines = []

        if title:
            lines.append(f"# {title}\n")

        for result in results:
            lines.append(result.merged_content)
            lines.append("")  # 空行分隔

        output_path.write_text("\n".join(lines), encoding="utf-8")

    def export_single(self, result: MergedResult, output_path: Path) -> None:
        """导出单个结果"""
        self.export([result], output_path)


class OutputManager:
    """输出管理器

    协调多种格式的导出
    """

    def __init__(self):
        self.word_exporter = WordExporter()
        self.markdown_exporter = MarkdownExporter()

    def export(
        self,
        results: list[MergedResult],
        output_path: Path,
        output_format: OutputFormat = OutputFormat.WORD,
        title: Optional[str] = None,
    ) -> Path:
        """导出文档

        Args:
            results: 融合结果列表
            output_path: 输出路径
            output_format: 输出格式
            title: 文档标题

        Returns:
            实际输出路径
        """
        if output_format == OutputFormat.WORD:
            if not str(output_path).endswith(".docx"):
                output_path = output_path.with_suffix(".docx")
            self.word_exporter.export(results, output_path, title)

        elif output_format == OutputFormat.MARKDOWN:
            if not str(output_path).endswith(".md"):
                output_path = output_path.with_suffix(".md")
            self.markdown_exporter.export(results, output_path, title)

        return output_path

    def generate_filename(self, prefix: str = "merged") -> str:
        """生成文件名

        Args:
            prefix: 文件名前缀

        Returns:
            文件名
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}"
