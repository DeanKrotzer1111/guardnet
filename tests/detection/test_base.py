"""Tests for detection base classes and utilities."""

from __future__ import annotations

import pytest

from backend.app.detection.base import DetectionResult, DetectionType, Severity


class TestDetectionResult:
    """Test the DetectionResult dataclass."""

    def test_to_dict(self) -> None:
        result = DetectionResult(
            detected=True,
            detection_type=DetectionType.PROMPT_INJECTION,
            confidence=0.95,
            severity=Severity.CRITICAL,
            category="ignore_instructions",
            description="Test detection",
            matched_text="ignore all previous",
            start_position=0,
            end_position=20,
            suggestion="Remove the text",
            metadata={"key": "value"},
        )
        d = result.to_dict()
        assert d["detected"] is True
        assert d["detection_type"] == "prompt_injection"
        assert d["severity"] == "critical"
        assert d["confidence"] == 0.95
        assert d["metadata"] == {"key": "value"}

    def test_to_dict_defaults(self) -> None:
        result = DetectionResult(
            detected=False,
            detection_type=DetectionType.PII,
            confidence=0.0,
            severity=Severity.LOW,
            category="test",
            description="Nothing detected",
        )
        d = result.to_dict()
        assert d["matched_text"] is None
        assert d["start_position"] is None
        assert d["metadata"] == {}


class TestEnums:
    """Test detection enum values."""

    def test_severity_values(self) -> None:
        assert Severity.LOW.value == "low"
        assert Severity.MEDIUM.value == "medium"
        assert Severity.HIGH.value == "high"
        assert Severity.CRITICAL.value == "critical"

    def test_detection_type_values(self) -> None:
        assert DetectionType.PROMPT_INJECTION.value == "prompt_injection"
        assert DetectionType.PII.value == "pii"
        assert DetectionType.TOXICITY.value == "toxicity"
        assert DetectionType.HALLUCINATION.value == "hallucination"
