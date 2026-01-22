"""摘要生成模块测试"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from docmergecore.analysis import ChunkSummarizer, Summarizer, create_summarizer
from docmergecore.models import (
    AIResponse,
    BlockType,
    DocumentBlock,
    ProviderType,
    TokenUsage,
)


class MockProvider:
    """模拟AI提供商"""

    def __init__(self, response_content: str = "测试摘要"):
        self.response_content = response_content

    async def generate(
        self,
        prompt: str,
        model=None,
        max_tokens=None,
        temperature=0.7,
    ):
        return AIResponse(
            content=self.response_content,
            model="mock-model",
            usage=TokenUsage(prompt_tokens=100, completion_tokens=50, total_tokens=150),
            latency_ms=100,
        )


class TestSummarizer:
    """摘要生成器测试"""

    def test_init(self):
        provider = MockProvider()
        summarizer = Summarizer(provider)
        assert summarizer.provider == provider

    @pytest.mark.asyncio
    async def test_summarize_single(self):
        provider = MockProvider("这是摘要内容")
        summarizer = Summarizer(provider)

        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="原始内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        summary = await summarizer.summarize(block)
        assert summary == "这是摘要内容"

    @pytest.mark.asyncio
    async def test_summarize_with_custom_prompt(self):
        provider = MockProvider("自定义摘要")
        summarizer = Summarizer(provider)

        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="原始内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        custom_prompt = "请总结：{content}"
        summary = await summarizer.summarize(block, custom_prompt=custom_prompt)
        assert summary == "自定义摘要"

    @pytest.mark.asyncio
    async def test_batch_summarize_single(self):
        provider = MockProvider("1. 摘要1")
        summarizer = Summarizer(provider)

        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="内容1",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        summaries = await summarizer.batch_summarize([block])
        assert len(summaries) == 1

    @pytest.mark.asyncio
    async def test_batch_summarize_empty(self):
        provider = MockProvider()
        summarizer = Summarizer(provider)

        summaries = await summarizer.batch_summarize([])
        assert summaries == []


class TestChunkSummarizer:
    """块摘要生成器测试"""

    @pytest.mark.asyncio
    async def test_process_empty(self):
        provider = MockProvider()
        processor = ChunkSummarizer(provider)

        results = await processor.process([])
        assert results == []

    @pytest.mark.asyncio
    async def test_process_single(self):
        provider = MockProvider("摘要内容")
        processor = ChunkSummarizer(provider)

        block = DocumentBlock(
            block_id="b1",
            block_type=BlockType.PARAGRAPH,
            content="原始内容",
            formatting=None,
            source_doc="test.docx",
            position=None,
        )

        results = await processor.process([block])
        assert len(results) == 1
        assert results[0].summary == "摘要内容"

    @pytest.mark.asyncio
    async def test_process_multiple(self):
        provider = MockProvider("摘要")
        processor = ChunkSummarizer(provider)

        blocks = [
            DocumentBlock(
                block_id=f"b{i}",
                block_type=BlockType.PARAGRAPH,
                content=f"内容{i}",
                formatting=None,
                source_doc="test.docx",
                position=None,
            )
            for i in range(3)
        ]

        results = await processor.process(blocks)
        assert len(results) == 3
        for result in results:
            assert result.summary == "摘要"


class TestCreateSummarizer:
    """创建摘要生成器测试"""

    def test_create_ollama_summarizer(self):
        config = {
            "base_url": "http://localhost:11434",
            "model": "qwen2.5:1.5b",
        }

        class MockFactory:
            def create(self, config):
                return MockProvider()

        with pytest.MonkeyPatch.context() as mp:
            mp.setattr("docmergecore.analysis.summarizer.ProviderFactory", MockFactory)
            summarizer = create_summarizer(ProviderType.OLLAMA, config)
            assert summarizer is not None
