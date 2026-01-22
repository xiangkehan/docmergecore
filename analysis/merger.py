"""融合模块

智能融合多个文档内容
"""

from typing import Optional

from docmergecore.models import (
    AIResponse,
    BlockType,
    DocumentBlock,
    MergedResult,
    ProviderType,
    TokenUsage,
)
from docmergecore.providers import AIBaseProvider, ProviderConfig, ProviderFactory


class MergingEngine:
    """融合引擎

    使用AI将多个相似内容融合为一个连贯文档
    """

    DEFAULT_PROMPT = """请将以下多个相似的内容片段融合为一个连贯的段落。

要求：
1. 保留所有关键信息和观点
2. 去除重复和冗余
3. 保持逻辑连贯
4. 语言通顺自然

内容片段：
{contents}

融合结果："""

    CONFLICT_PROMPT = """以下内容存在冲突，请判断并解决。

内容A：{content_a}
内容B：{content_b}

请判断哪个更准确，或提供一个综合的正确答案。

判断结果："""

    def __init__(self, provider: AIBaseProvider):
        self.provider = provider

    async def merge(
        self,
        blocks: list[DocumentBlock],
        custom_prompt: Optional[str] = None,
    ) -> MergedResult:
        """融合多个块

        Args:
            blocks: 要融合的文档块列表
            custom_prompt: 自定义提示词

        Returns:
            融合结果
        """
        contents = self._format_blocks(blocks)
        prompt = (custom_prompt or self.DEFAULT_PROMPT).format(contents=contents)

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=2000,
            temperature=0.5,
        )

        return MergedResult(
            result_id=f"merged_{hash(contents) % 10000}",
            merged_content=response.content,
            source_blocks=blocks,
            confidence_score=0.8,
            generation_model=self.provider.config.model or "unknown",
        )

    async def resolve_conflict(
        self,
        block1: DocumentBlock,
        block2: DocumentBlock,
    ) -> str:
        """解决内容冲突

        Args:
            block1: 第一个块
            block2: 第二个块

        Returns:
            解决后的内容
        """
        prompt = self.CONFLICT_PROMPT.format(
            content_a=block1.content, content_b=block2.content
        )

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=500,
            temperature=0.3,
        )

        return response.content

    def _format_blocks(self, blocks: list[DocumentBlock]) -> str:
        """格式化块列表"""
        parts = []
        for i, block in enumerate(blocks):
            source = block.source_doc or "未知来源"
            parts.append(f"[{i + 1}] 来自 {source}：{block.content}")
        return "\n\n".join(parts)


def create_merger(provider_type: ProviderType, config: dict) -> MergingEngine:
    """创建融合引擎

    Args:
        provider_type: 提供商类型
        config: 提供商配置

    Returns:
        MergingEngine实例
    """
    provider_config = ProviderConfig(
        provider_type=provider_type,
        api_key=config.get("api_key"),
        base_url=config.get("base_url"),
        model=config.get("model", ""),
    )

    provider = ProviderFactory.create(provider_config)
    return MergingEngine(provider)
