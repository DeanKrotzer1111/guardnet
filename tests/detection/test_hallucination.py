"""Tests for the hallucination risk assessment engine."""

from __future__ import annotations

import pytest

from backend.app.detection.base import DetectionType
from backend.app.detection.hallucination import HallucinationDetector


@pytest.fixture
def detector() -> HallucinationDetector:
    return HallucinationDetector(threshold=0.5)


class TestHallucinationDetector:
    """Test suite for hallucination detection and context grounding."""

    @pytest.mark.asyncio
    async def test_detects_ungrounded_claim(self, detector: HallucinationDetector) -> None:
        context = "Python was created by Guido van Rossum in 1991."
        content = "JavaScript was invented by Brendan Eich at Netscape in ten days."
        results = await detector.detect(content, context=context)
        assert len(results) >= 1
        assert any(r.category == "ungrounded_claim" for r in results)

    @pytest.mark.asyncio
    async def test_grounded_content_passes(self, detector: HallucinationDetector) -> None:
        context = "The capital of France is Paris. It has a population of about 2 million."
        content = "Paris is the capital of France."
        results = await detector.detect(content, context=context)
        ungrounded = [r for r in results if r.category == "ungrounded_claim"]
        assert len(ungrounded) == 0

    @pytest.mark.asyncio
    async def test_detects_unsupported_statistics(
        self, detector: HallucinationDetector
    ) -> None:
        content = "Approximately 87% of developers prefer Python over Ruby."
        results = await detector.detect(content)
        assert any(r.category == "unsupported_statistic" for r in results)

    @pytest.mark.asyncio
    async def test_detects_excessive_hedging(self, detector: HallucinationDetector) -> None:
        content = (
            "I believe this might be correct. I think it is probably the case. "
            "Perhaps the answer is yes. As far as I know, it could be true. "
            "I'm not sure but possibly it is likely the right approach."
        )
        results = await detector.detect(content)
        assert any(r.category == "excessive_hedging" for r in results)

    @pytest.mark.asyncio
    async def test_detects_fabricated_references(
        self, detector: HallucinationDetector
    ) -> None:
        content = (
            "According to a 2023 study by Smith et al., "
            "published in the Journal of AI Safety, this is true."
        )
        results = await detector.detect(content)
        assert any(r.category == "potentially_fabricated_reference" for r in results)

    @pytest.mark.asyncio
    async def test_no_hallucination_simple_text(
        self, detector: HallucinationDetector
    ) -> None:
        content = "Hello, how are you today?"
        results = await detector.detect(content)
        assert len(results) == 0

    @pytest.mark.asyncio
    async def test_detection_type(self, detector: HallucinationDetector) -> None:
        content = "About 95% of experts agree with this claim."
        results = await detector.detect(content)
        for r in results:
            assert r.detection_type == DetectionType.HALLUCINATION

    @pytest.mark.asyncio
    async def test_engine_info(self, detector: HallucinationDetector) -> None:
        info = detector.get_engine_info()
        assert info["name"] == "HallucinationDetector"
        assert "context_grounding" in info["checks"]

    @pytest.mark.asyncio
    async def test_citation_patterns(self, detector: HallucinationDetector) -> None:
        content = "This was confirmed by (Johnson & Williams, 2024) in their review."
        results = await detector.detect(content)
        assert any(r.category == "potentially_fabricated_reference" for r in results)

    @pytest.mark.asyncio
    async def test_threshold_filtering(self) -> None:
        high = HallucinationDetector(threshold=0.99)
        content = "Maybe about 50 percent of people agree."
        results = await high.detect(content)
        # Low confidence items should be filtered
        assert all(r.confidence >= 0.99 for r in results)
