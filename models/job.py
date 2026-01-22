"""处理任务数据模型"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .enums import OutputFormat, ProcessingStage, ProviderType


@dataclass
class ProcessingConfig:
    """处理配置"""

    chunk_size: int = 3000
    chunk_overlap: int = 200
    output_format: OutputFormat = OutputFormat.WORD
    split_analysis_model: ProviderType = ProviderType.DEEPSEEK
    merge_model: ProviderType = ProviderType.DEEPSEEK
    summarization_model: ProviderType = ProviderType.OLLAMA
    embedding_model: str = "all-MiniLM-L6-v2"
    language: str = "zh"
    keep_images: bool = True


@dataclass
class ProcessingJob:
    """处理任务

    代表一次完整的文档处理任务
    """

    job_id: str
    input_docs: list[Path]
    config: ProcessingConfig
    stage: ProcessingStage = ProcessingStage.INIT
    progress: float = 0.0
    results: Optional[list] = None
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None


@dataclass
class ProgressUpdate:
    """进度更新"""

    stage: ProcessingStage
    progress: float
    message: str
    current_item: Optional[str] = None
    total_items: int = 0


@dataclass
class ExportResult:
    """导出结果"""

    output_path: Path
    format: OutputFormat
    file_size: int
    success: bool
    error_message: Optional[str] = None
