"""Base classes for detection engines."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Severity(str, Enum):
    """Threat severity levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class DetectionType(str, Enum):
    """Types of content safety detections."""

    PROMPT_INJECTION = "prompt_injection"
    PII = "pii"
    TOXICITY = "toxicity"
    HALLUCINATION = "hallucination"


@dataclass
class DetectionResult:
    """Result from a single detection engine."""

    detected: bool
    detection_type: DetectionType
    confidence: float  # 0.0 - 1.0
    severity: Severity
    category: str
    description: str
    matched_text: str | None = None
    start_position: int | None = None
    end_position: int | None = None
    suggestion: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "detected": self.detected,
            "detection_type": self.detection_type.value,
            "confidence": round(self.confidence, 4),
            "severity": self.severity.value,
            "category": self.category,
            "description": self.description,
            "matched_text": self.matched_text,
            "start_position": self.start_position,
            "end_position": self.end_position,
            "suggestion": self.suggestion,
            "metadata": self.metadata,
        }


class BaseDetector(ABC):
    """Abstract base class for all detection engines."""

    @abstractmethod
    async def detect(self, content: str, **kwargs: Any) -> list[DetectionResult]:
        """Analyze content and return detection results."""
        ...

    @abstractmethod
    def get_engine_info(self) -> dict[str, Any]:
        """Return metadata about this detection engine."""
        ...
