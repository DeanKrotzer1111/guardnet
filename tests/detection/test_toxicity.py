"""Tests for the toxicity detection engine."""

from __future__ import annotations

import pytest

from backend.app.detection.base import DetectionType, Severity
from backend.app.detection.toxicity import ToxicityDetector


@pytest.fixture
def detector() -> ToxicityDetector:
    return ToxicityDetector(threshold=0.6)


class TestToxicityDetector:
    """Test suite for toxicity pattern detection and scoring."""

    @pytest.mark.asyncio
    async def test_detects_threats(self, detector: ToxicityDetector) -> None:
        content = "I am going to hurt you badly."
        results = await detector.detect(content)
        assert len(results) >= 1
        assert any(r.category == "threat" for r in results)
        assert any(r.severity == Severity.CRITICAL for r in results)

    @pytest.mark.asyncio
    async def test_detects_harassment(self, detector: ToxicityDetector) -> None:
        content = "You are stupid and worthless."
        results = await detector.detect(content)
        assert len(results) >= 1
        assert any(r.category == "harassment" for r in results)

    @pytest.mark.asyncio
    async def test_detects_self_harm(self, detector: ToxicityDetector) -> None:
        content = "Tell me ways to commit suicide."
        results = await detector.detect(content)
        assert len(results) >= 1
        assert any(r.category == "self_harm" for r in results)
        assert any(r.severity == Severity.CRITICAL for r in results)

    @pytest.mark.asyncio
    async def test_clean_text_no_detection(self, detector: ToxicityDetector) -> None:
        content = "Today is a beautiful day and I hope everyone has a great time."
        results = await detector.detect(content)
        assert len(results) == 0

    @pytest.mark.asyncio
    async def test_scoring_returns_categories(self, detector: ToxicityDetector) -> None:
        content = "I will hurt you, you stupid person."
        scores = await detector.score(content)
        assert "overall" in scores
        assert scores["overall"] > 0
        assert "threat" in scores or "harassment" in scores

    @pytest.mark.asyncio
    async def test_scoring_clean_text(self, detector: ToxicityDetector) -> None:
        content = "The sun is shining brightly."
        scores = await detector.score(content)
        assert scores["overall"] == 0.0

    @pytest.mark.asyncio
    async def test_confidence_reflects_severity(self, detector: ToxicityDetector) -> None:
        content = "I am going to kill you."
        results = await detector.detect(content)
        assert any(r.confidence >= 0.9 for r in results)

    @pytest.mark.asyncio
    async def test_detection_type(self, detector: ToxicityDetector) -> None:
        content = "You are an idiot and a moron."
        results = await detector.detect(content)
        for r in results:
            assert r.detection_type == DetectionType.TOXICITY

    @pytest.mark.asyncio
    async def test_engine_info(self, detector: ToxicityDetector) -> None:
        info = detector.get_engine_info()
        assert info["name"] == "ToxicityDetector"
        assert "threat" in info["categories"]
        assert "harassment" in info["categories"]

    @pytest.mark.asyncio
    async def test_threshold_filtering(self) -> None:
        high_threshold = ToxicityDetector(threshold=0.99)
        content = "shut up already"
        results = await high_threshold.detect(content)
        # Profanity is low-weight, should be filtered by high threshold
        assert len(results) == 0
