"""Core content scanning orchestrator.

Coordinates multiple detection engines, aggregates results, and applies
policy rules to produce a unified scan response.
"""

from __future__ import annotations

import time
import uuid
from datetime import UTC, datetime
from typing import Any

from backend.app.detection.base import DetectionResult, DetectionType
from backend.app.detection.hallucination import HallucinationDetector
from backend.app.detection.pii import PIIDetector
from backend.app.detection.prompt_injection import PromptInjectionDetector
from backend.app.detection.toxicity import ToxicityDetector
from backend.app.schemas.scan import DetectionDetail, ScanRequest, ScanResponse

ALL_DETECTOR_NAMES = {"prompt_injection", "pii", "toxicity", "hallucination"}


class ScanService:
    """Orchestrates content safety scans across all detection engines."""

    def __init__(
        self,
        prompt_injection_threshold: float = 0.7,
        toxicity_threshold: float = 0.6,
        hallucination_threshold: float = 0.5,
        pii_confidence_threshold: float = 0.8,
    ) -> None:
        self.prompt_injection_detector = PromptInjectionDetector(
            threshold=prompt_injection_threshold
        )
        self.pii_detector = PIIDetector(confidence_threshold=pii_confidence_threshold)
        self.toxicity_detector = ToxicityDetector(threshold=toxicity_threshold)
        self.hallucination_detector = HallucinationDetector(threshold=hallucination_threshold)

    async def scan(self, request: ScanRequest) -> ScanResponse:
        """Run a full content safety scan and return aggregated results."""
        start_time = time.monotonic()
        scan_id = str(uuid.uuid4())

        detectors_to_run = set(request.detectors) if request.detectors else ALL_DETECTOR_NAMES
        detectors_to_run &= ALL_DETECTOR_NAMES  # Validate names

        all_results: list[DetectionResult] = []

        # Run selected detectors
        if "prompt_injection" in detectors_to_run:
            results = await self.prompt_injection_detector.detect(request.content)
            all_results.extend(results)

        if "pii" in detectors_to_run:
            results = await self.pii_detector.detect(request.content)
            all_results.extend(results)

        if "toxicity" in detectors_to_run:
            results = await self.toxicity_detector.detect(request.content)
            all_results.extend(results)

        if "hallucination" in detectors_to_run:
            results = await self.hallucination_detector.detect(
                request.content, context=request.context
            )
            all_results.extend(results)

        # PII redaction
        redacted_content: str | None = None
        redactions: list[dict[str, Any]] | None = None
        if request.redact_pii and "pii" in detectors_to_run:
            redacted_content, redactions = self.pii_detector.redact(request.content)

        # Aggregate
        detection_details = [self._result_to_detail(r) for r in all_results]
        detection_summary = self._summarize_detections(all_results)
        risk_score = self._compute_risk_score(all_results)
        is_safe = len(all_results) == 0

        processing_time = (time.monotonic() - start_time) * 1000

        return ScanResponse(
            scan_id=scan_id,
            timestamp=datetime.now(UTC),
            is_safe=is_safe,
            risk_score=risk_score,
            detections=detection_details,
            detection_summary=detection_summary,
            redacted_content=redacted_content,
            redactions=redactions,
            processing_time_ms=round(processing_time, 2),
            policy_action=self._determine_policy_action(all_results),
        )

    @staticmethod
    def _result_to_detail(result: DetectionResult) -> DetectionDetail:
        return DetectionDetail(
            detected=result.detected,
            detection_type=result.detection_type.value,
            confidence=round(result.confidence, 4),
            severity=result.severity.value,
            category=result.category,
            description=result.description,
            matched_text=result.matched_text,
            start_position=result.start_position,
            end_position=result.end_position,
            suggestion=result.suggestion,
            metadata=result.metadata,
        )

    @staticmethod
    def _summarize_detections(results: list[DetectionResult]) -> dict[str, int]:
        summary: dict[str, int] = {}
        for r in results:
            key = r.detection_type.value
            summary[key] = summary.get(key, 0) + 1
        return summary

    @staticmethod
    def _compute_risk_score(results: list[DetectionResult]) -> float:
        """Weighted risk score: max confidence across detection types, boosted by variety."""
        if not results:
            return 0.0

        max_confidence = max(r.confidence for r in results)
        type_count = len({r.detection_type for r in results})
        variety_boost = min(0.15, (type_count - 1) * 0.05)
        return min(1.0, round(max_confidence + variety_boost, 4))

    @staticmethod
    def _determine_policy_action(results: list[DetectionResult]) -> str | None:
        """Simple default action determination based on severity."""
        if not results:
            return None
        severities = {r.severity.value for r in results}
        if "critical" in severities:
            return "block"
        if "high" in severities:
            return "alert"
        return "flag"
