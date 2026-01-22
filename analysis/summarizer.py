"""摘要生成模块

使用AI生成文档摘要
"""

from typing import Optional

from docmergecore.models import AIResponse, DocumentBlock, ProviderType
from docmergecore.providers import AIBaseProvider, ProviderConfig, ProviderFactory


class Summarizer:
    """摘要生成器

    使用AI生成文档块的简洁摘要
    """

    DEFAULT_PROMPT = """请为以下内容生成一个简洁的摘要（100-200字），保留核心信息和关键观点：

{content}

摘要："""

    BATCH_PROMPT = """请为以下多个内容片段分别生成简洁摘要（每个50-100字），保持格式一致：

{contents}

请按以下格式输出：
1. [摘要1]
2. [摘要2]
3. [摘要3]
..."""

    def __init__(self, provider: AIBaseProvider):
        self.provider = provider

    async def summarize(
        self,
        block: DocumentBlock,
        max_length: int = 200,
        custom_prompt: Optional[str] = None,
    ) -> str:
        """生成单个块的摘要

        Args:
            block: 文档块
            max_length: 最大摘要长度
            custom_prompt: 自定义提示词

        Returns:
            摘要文本
        """
        prompt = (custom_prompt or self.DEFAULT_PROMPT).format(content=block.content)

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=max_length,
            temperature=0.3,
        )

        return response.content.strip()

    async def batch_summarize(
        self,
        blocks: list[DocumentBlock],
        max_length: int = 100,
    ) -> list[str]:
        """批量生成摘要

        Args:
            blocks: 文档块列表
            max_length: 每个摘要的最大长度

        Returns:
            摘要列表
        """
        if not blocks:
            return []

        if len(blocks) == 1:
            return [await self.summarize(blocks[0], max_length)]

        contents = "\n\n--- 分隔符 ---\n\n".join(
            f"[片段{i + 1}] {block.content}" for i, block in enumerate(blocks)
        )

        prompt = self.BATCH_PROMPT.format(contents=contents)

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=len(blocks) * max_length,
            temperature=0.3,
        )

        summaries = self._parse_summaries(response.content, len(blocks))
        return summaries

    def _parse_summaries(self, content: str, expected_count: int) -> list[str]:
        """解析AI返回的摘要列表

        Args:
            content: AI返回的原始内容
            expected_count: 期望的摘要数量

        Returns:
            摘要列表
        """
        summaries = []

        lines = content.strip().split("\n")
        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith(f"{len(summaries) + 1}."):
                summary = line[len(str(len(summaries) + 1)) + 1 :].strip()
                summaries.append(summary)
            elif line.startswith(f"[摘要{len(summaries) + 1}]"):
                summary = line[len(f"[摘要{len(summaries) + 1}]") :].strip()
                summaries.append(summary)

        while len(summaries) < expected_count:
            summaries.append("")

        return summaries[:expected_count]


class ChunkSummarizer:
    """块摘要生成器

    批量处理文档并生成每块的摘要
    """

    def __init__(self, provider: AIBaseProvider):
        self.summarizer = Summarizer(provider)

    async def process(
        self,
        blocks: list[DocumentBlock],
        show_progress: bool = False,
    ) -> list[DocumentBlock]:
        """处理文档块，添加摘要

        Args:
            blocks: 文档块列表
            show_progress: 是否显示进度

        Returns:
            带摘要的文档块列表
        """
        results = []

        for i, block in enumerate(blocks):
            if show_progress:
                print(f"处理块 {i + 1}/{len(blocks)}...")

            summary = await self.summarizer.summarize(block)
            block.summary = summary
            results.append(block)

        return results


def create_summarizer(provider_type: ProviderType, config: dict) -> Summarizer:
    """创建摘要生成器

    Args:
        provider_type: 提供商类型
        config: 提供商配置

    Returns:
        Summarizer实例
    """
    provider_config = ProviderConfig(
        provider_type=provider_type,
        api_key=config.get("api_key"),
        base_url=config.get("base_url"),
        model=config.get("model", ""),
    )

    provider = ProviderFactory.create(provider_config)
    return Summarizer(provider)
