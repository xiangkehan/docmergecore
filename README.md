# DocMergeCore

文档语义去重融合核心库。

## 功能特性

- **文档提取**：支持 Word 文档内容解析
- **语义分析**：基于 Embedding 的相似度计算
- **智能分割**：AI 驱动的文档分割点检测
- **内容去重**：智能识别和去除重复内容
- **文档融合**：多文档智能融合
- **多格式导出**：支持 Word 和 Markdown 格式输出

## 安装

```bash
pip install docmergecore
```

## 快速使用

```python
from docmergecore import DocMerge

merger = DocMerge()
results = merger.merge(
    documents=["doc1.docx", "doc2.docx"],
    output_format="word"
)
```

## 文档

详细文档请参考 [docs](./docs/) 目录。
