"""分割分析模块

使用AI检测文档最佳分割位置
"""

from typing import Optional

from docmergecore.models import AIResponse, Document, SplitPoint, TokenUsage
from docmergecore.providers import AIBaseProvider, ProviderConfig, ProviderFactory


class SplitPointAnalyzer:
    """分割点分析器

    使用AI检测文档的最佳分割位置
    """

    DEFAULT_PROMPT = """请分析以下文档内容，确定自然的分割点位置。

文档内容：
{doc_text}

请分析后返回分割点列表。每个分割点应该是一个主题或章节的自然结束点，新主题的开始点。

格式要求：
- 分割点位置用字符偏移量表示
- 说明为什么在这里分割
- 置信度 0.0-1.0

返回JSON格式：
{{
    "split_points": [
        {{
            "position": 1500,
            "before_id": "block_10",
            "after_id": "block_11",
            "reasoning": "这里是第三章结束，第四章开始的自然分割点",
            "confidence": 0.9
        }}
    ]
}}

如果不需要分割，返回：{{"split_points": []}}"""

    def __init__(self, provider: AIBaseProvider):
        self.provider = provider

    async def analyze(
        self,
        document: Document,
        custom_prompt: Optional[str] = None,
    ) -> list[SplitPoint]:
        """分析文档并返回分割点

        Args:
            document: 文档对象
            custom_prompt: 自定义提示词

        Returns:
            分割点列表
        """
        doc_text = self._format_document(document)
        prompt = (custom_prompt or self.DEFAULT_PROMPT).format(doc_text=doc_text)

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=1000,
            temperature=0.3,
        )

        split_points = self._parse_response(response.content)
        return split_points

    async def analyze_text(
        self,
        text: str,
        custom_prompt: Optional[str] = None,
    ) -> list[SplitPoint]:
        """分析纯文本并返回分割点

        Args:
            text: 文本内容
            custom_prompt: 自定义提示词

        Returns:
            分割点列表
        """
        prompt = (custom_prompt or self.DEFAULT_PROMPT).format(doc_text=text)

        response = await self.provider.generate(
            prompt=prompt,
            max_tokens=1000,
            temperature=0.3,
        )

        split_points = self._parse_response(response.content)
        return split_points

    def _format_document(self, document: Document) -> str:
        """格式化文档为文本"""
        parts = []
        for block in document.blocks:
            if block.block_type.value == "heading":
                parts.append(f"\n## {block.content}\n")
            else:
                parts.append(block.content)
        return "\n".join(parts)

    def _parse_response(self, content: str) -> list[SplitPoint]:
        """解析AI返回的分割点

        Args:
            content: AI返回的原始内容

        Returns:
            分割点列表
        """
        import json

        split_points = []

        try:
            data = json.loads(content)
            points = data.get("split_points", [])

            for point in points:
                split_point = SplitPoint(
                    position=point.get("position", 0),
                    before_block_id=point.get("before_id", ""),
                    after_block_id=point.get("after_id", ""),
                    reasoning=point.get("reasoning", ""),
                    confidence=point.get("confidence", 0.5),
                )
                split_points.append(split_point)

        except json.JSONDecodeError:
            pass

        return split_points


def create_split_analyzer(
    provider_type: ProviderType, config: dict
) -> SplitPointAnalyzer:
    """创建分割分析器

    Args:
        provider_type: 提供商类型
        config: 提供商配置

    Returns:
        SplitPointAnalyzer实例
    """
    provider_config = ProviderConfig(
        provider_type=provider_type,
        api_key=config.get("api_key"),
        base_url=config.get("base_url"),
        model=config.get("model", ""),
    )

    provider = ProviderFactory.create(provider_config)
    return SplitPointAnalyzer(provider)
