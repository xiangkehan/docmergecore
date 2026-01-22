"""主API测试"""

from unittest.mock import AsyncMock, patch
from pathlib import Path

import pytest

from docmergecore import DocMerge, create_docmerge


class TestDocMerge:
    """DocMerge主类测试"""

    def test_init(self):
        with patch("docmergecore.main.SettingsManager") as mock_settings:
            mock_settings.return_value.load.return_value = None
            docmerge = DocMerge()
            assert docmerge is not None

    def test_create_docmerge(self):
        docmerge = create_docmerge()
        assert isinstance(docmerge, DocMerge)


class TestDocMergeIntegration:
    """DocMerge集成测试"""

    @pytest.mark.asyncio
    async def test_full_pipeline(self):
        with patch("docmergecore.main.PipelineOrchestrator") as mock_pipeline:
            mock_instance = AsyncMock()
            mock_instance.process.return_value = []
            mock_instance.output_manager.generate_filename.return_value = (
                "test_output.docx"
            )
            mock_pipeline.return_value = mock_instance

            docmerge = create_docmerge()
            result = docmerge.merge(
                documents=["doc1.docx", "doc2.docx"],
                output_format="word",
            )

            assert result["success"] is True
            assert mock_instance.process.called
