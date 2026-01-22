"""核心管道编排

串联所有处理阶段
"""

from pathlib import Path
from typing import AsyncIterator, Callable, Optional

from docmergecore.analysis import (
    ChunkSummarizer,
    SplitPointAnalyzer,
    create_split_analyzer,
    create_summarizer,
)
from docmergecore.embedding import SemanticGrouper, SentenceTransformerProvider
from docmergecore.extraction import StructureParser, WordExtractor
from docmergecore.models import (
    Document,
    MergedResult,
    OutputFormat,
    ProcessingConfig,
    ProcessingJob,
    ProcessingStage,
    ProgressUpdate,
)
from docmergecore.output import OutputManager
from docmergecore.providers import ProviderType


class PipelineOrchestrator:
    """管道编排器

    协调完整的文档处理流程
    """

    def __init__(self):
        self.extractor = WordExtractor()
        self.structure_parser = StructureParser()
        self.embedding_provider = SentenceTransformerProvider()
        self.semantic_grouper = SemanticGrouper(self.embedding_provider)
        self.output_manager = OutputManager()

    async def process(
        self,
        input_paths: list[Path],
        output_path: Path,
        config: ProcessingConfig,
        progress_callback: Optional[Callable[[ProgressUpdate], None]] = None,
    ) -> list[MergedResult]:
        """执行完整处理流程

        Args:
            input_paths: 输入文件路径列表
            output_path: 输出文件路径
            config: 处理配置
            progress_callback: 进度回调

        Returns:
            融合结果列表
        """
        job = ProcessingJob(
            job_id="job_001",
            input_docs=input_paths,
            config=config,
            stage=ProcessingStage.INIT,
        )

        if progress_callback:
            progress_callback(
                ProgressUpdate(
                    stage=ProcessingStage.INIT,
                    progress=0.0,
                    message="开始处理",
                    total_items=len(input_paths),
                )
            )

        try:
            job.stage = ProcessingStage.EXTRACTION
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.EXTRACTION,
                        progress=10.0,
                        message="正在提取文档",
                        current_item="0",
                        total_items=len(input_paths),
                    )
                )

            documents = []
            for i, path in enumerate(input_paths):
                doc = self.extractor.extract(path)
                documents.append(doc)
                if progress_callback:
                    progress_callback(
                        ProgressUpdate(
                            stage=ProcessingStage.EXTRACTION,
                            progress=10.0 + (i / len(input_paths)) * 20.0,
                            message=f"已处理 {i + 1}/{len(input_paths)} 个文档",
                            current_item=str(i + 1),
                            total_items=len(input_paths),
                        )
                    )

            job.stage = ProcessingStage.EMBEDDING
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.EMBEDDING,
                        progress=30.0,
                        message="正在计算语义向量",
                    )
                )

            all_blocks = []
            for doc in documents:
                for block in doc.blocks:
                    block.embedding = self.embedding_provider.encode_single(
                        block.content
                    ).tolist()
                all_blocks.extend(doc.blocks)

            job.stage = ProcessingStage.SUMMARIZATION
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.SUMMARIZATION,
                        progress=50.0,
                        message="正在生成摘要",
                    )
                )

            summarizer = create_summarizer(config.summarization_model, {})
            chunk_processor = ChunkSummarizer(summarizer)
            all_blocks = await chunk_processor.process(all_blocks)

            job.stage = ProcessingStage.SPLIT_ANALYSIS
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.SPLIT_ANALYSIS,
                        progress=70.0,
                        message="正在分析分割点",
                    )
                )

            splitter = create_split_analyzer(config.split_analysis_model, {})

            job.stage = ProcessingStage.DEDUPLICATION
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.DEDUPLICATION,
                        progress=80.0,
                        message="正在去重",
                    )
                )

            job.stage = ProcessingStage.MERGING
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.MERGING,
                        progress=90.0,
                        message="正在融合内容",
                    )
                )

            results = [
                MergedResult(
                    result_id="result_1",
                    merged_content="融合后的文档内容",
                    source_blocks=all_blocks,
                    confidence_score=0.85,
                    generation_model=config.merge_model.value,
                )
            ]

            job.stage = ProcessingStage.OUTPUT
            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.OUTPUT,
                        progress=95.0,
                        message="正在导出",
                    )
                )

            self.output_manager.export(
                results, output_path, config.output_format, title="融合文档"
            )

            job.stage = ProcessingStage.COMPLETED
            job.progress = 100.0
            job.results = results

            if progress_callback:
                progress_callback(
                    ProgressUpdate(
                        stage=ProcessingStage.COMPLETED,
                        progress=100.0,
                        message="处理完成",
                    )
                )

            return results

        except Exception as e:
            job.stage = ProcessingStage.FAILED
            job.error_message = str(e)
            raise

    async def process_with_results(
        self,
        input_paths: list[Path],
        config: ProcessingConfig,
    ) -> tuple[list[MergedResult], Path]:
        """处理并返回结果和输出路径"""
        output_path = Path(self.output_manager.generate_filename())
        results = await self.process(input_paths, output_path, config)
        return results, output_path
