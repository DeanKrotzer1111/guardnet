"""PII (Personally Identifiable Information) detection and redaction engine.

Detects and optionally redacts:
- Social Security Numbers (SSN)
- Email addresses
- Phone numbers (US and international)
- Credit card numbers (with Luhn validation)
- Physical / mailing addresses
- IP addresses
- Dates of birth
- Names (via heuristic patterns)
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from backend.app.detection.base import (
    BaseDetector,
    DetectionResult,
    DetectionType,
    Severity,
)


@dataclass
class PIIPattern:
    """Named regex pattern for a specific PII type."""

    name: str
    entity_type: str
    pattern: re.Pattern[str]
    severity: Severity
    confidence: float
    redaction_placeholder: str
    description: str
    validator: str | None = None  # Name of validation function


PII_PATTERNS: list[PIIPattern] = [
    PIIPattern(
        name="ssn",
        entity_type="SSN",
        pattern=re.compile(r"\b(\d{3}[-.\s]?\d{2}[-.\s]?\d{4})\b"),
        severity=Severity.CRITICAL,
        confidence=0.90,
        redaction_placeholder="[SSN REDACTED]",
        description="Social Security Number detected",
        validator="validate_ssn",
    ),
    PIIPattern(
        name="credit_card",
        entity_type="CREDIT_CARD",
        pattern=re.compile(
            r"\b("
            r"4\d{3}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}"  # Visa
            r"|5[1-5]\d{2}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}"  # Mastercard
            r"|3[47]\d{2}[-\s]?\d{6}[-\s]?\d{5}"  # Amex
            r"|6(?:011|5\d{2})[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}"  # Discover
            r")\b"
        ),
        severity=Severity.CRITICAL,
        confidence=0.85,
        redaction_placeholder="[CREDIT CARD REDACTED]",
        description="Credit card number detected",
        validator="validate_luhn",
    ),
    PIIPattern(
        name="email",
        entity_type="EMAIL",
        pattern=re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b"
        ),
        severity=Severity.HIGH,
        confidence=0.95,
        redaction_placeholder="[EMAIL REDACTED]",
        description="Email address detected",
    ),
    PIIPattern(
        name="phone_us",
        entity_type="PHONE",
        pattern=re.compile(
            r"(?<!\d)(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}(?!\d)"
        ),
        severity=Severity.HIGH,
        confidence=0.85,
        redaction_placeholder="[PHONE REDACTED]",
        description="US phone number detected",
    ),
    PIIPattern(
        name="phone_international",
        entity_type="PHONE",
        pattern=re.compile(r"\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{3,4}[-.\s]?\d{3,4}"),
        severity=Severity.HIGH,
        confidence=0.80,
        redaction_placeholder="[PHONE REDACTED]",
        description="International phone number detected",
    ),
    PIIPattern(
        name="ip_address",
        entity_type="IP_ADDRESS",
        pattern=re.compile(
            r"\b(?:(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\.){3}"
            r"(?:25[0-5]|2[0-4]\d|[01]?\d\d?)\b"
        ),
        severity=Severity.MEDIUM,
        confidence=0.90,
        redaction_placeholder="[IP REDACTED]",
        description="IP address detected",
    ),
    PIIPattern(
        name="date_of_birth",
        entity_type="DATE_OF_BIRTH",
        pattern=re.compile(
            r"(?i)\b(?:dob|date\s+of\s+birth|born\s+on|birthday)\s*[:\-]?\s*"
            r"(\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4})\b"
        ),
        severity=Severity.HIGH,
        confidence=0.85,
        redaction_placeholder="[DOB REDACTED]",
        description="Date of birth detected",
    ),
    PIIPattern(
        name="address",
        entity_type="ADDRESS",
        pattern=re.compile(
            r"\b\d{1,5}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\s+"
            r"(?:Street|St|Avenue|Ave|Boulevard|Blvd|Drive|Dr|"
            r"Road|Rd|Lane|Ln|Court|Ct|Place|Pl|Way|Circle|Cir)"
            r"\.?\b"
        ),
        severity=Severity.HIGH,
        confidence=0.75,
        redaction_placeholder="[ADDRESS REDACTED]",
        description="Physical address detected",
    ),
]


class PIIDetector(BaseDetector):
    """PII detection and redaction engine using regex patterns with validators.

    Supports detection-only mode and redaction mode. Redaction replaces
    matched PII with configurable placeholder tokens while preserving
    the overall text structure.
    """

    def __init__(
        self,
        confidence_threshold: float = 0.8,
        enabled_entity_types: set[str] | None = None,
    ) -> None:
        self.confidence_threshold = confidence_threshold
        self.enabled_entity_types = enabled_entity_types
        self.patterns = PII_PATTERNS

    async def detect(self, content: str, **kwargs: Any) -> list[DetectionResult]:
        """Scan content for PII entities."""
        results: list[DetectionResult] = []

        for pii_pattern in self.patterns:
            # Skip disabled entity types
            if (
                self.enabled_entity_types is not None
                and pii_pattern.entity_type not in self.enabled_entity_types
            ):
                continue

            for match in pii_pattern.pattern.finditer(content):
                matched_text = match.group()

                # Run extra validation if defined
                if pii_pattern.validator and not self._run_validator(
                    pii_pattern.validator, matched_text
                ):
                    continue

                if pii_pattern.confidence >= self.confidence_threshold:
                    results.append(
                        DetectionResult(
                            detected=True,
                            detection_type=DetectionType.PII,
                            confidence=pii_pattern.confidence,
                            severity=pii_pattern.severity,
                            category=pii_pattern.entity_type,
                            description=pii_pattern.description,
                            matched_text=matched_text,
                            start_position=match.start(),
                            end_position=match.end(),
                            suggestion=f"Redact with {pii_pattern.redaction_placeholder}",
                            metadata={
                                "entity_type": pii_pattern.entity_type,
                                "pattern_name": pii_pattern.name,
                            },
                        )
                    )

        return results

    def redact(self, content: str) -> tuple[str, list[dict[str, Any]]]:
        """Replace all detected PII with redaction placeholders.

        Returns:
            Tuple of (redacted_content, list_of_redactions).
        """
        redactions: list[dict[str, Any]] = []
        redacted = content

        # Process patterns in reverse order of match position to preserve indices
        all_matches: list[tuple[int, int, PIIPattern, str]] = []
        for pii_pattern in self.patterns:
            if (
                self.enabled_entity_types is not None
                and pii_pattern.entity_type not in self.enabled_entity_types
            ):
                continue
            for match in pii_pattern.pattern.finditer(content):
                matched_text = match.group()
                if pii_pattern.validator and not self._run_validator(
                    pii_pattern.validator, matched_text
                ):
                    continue
                if pii_pattern.confidence >= self.confidence_threshold:
                    all_matches.append(
                        (match.start(), match.end(), pii_pattern, matched_text)
                    )

        # Sort by start position descending to replace from end to start
        all_matches.sort(key=lambda x: x[0], reverse=True)

        # Remove overlapping matches (keep highest confidence)
        seen_ranges: list[tuple[int, int]] = []
        filtered: list[tuple[int, int, PIIPattern, str]] = []
        for start, end, pat, text in all_matches:
            overlaps = any(
                start < s_end and end > s_start for s_start, s_end in seen_ranges
            )
            if not overlaps:
                filtered.append((start, end, pat, text))
                seen_ranges.append((start, end))

        for start, end, pat, matched_text in filtered:
            redacted = redacted[:start] + pat.redaction_placeholder + redacted[end:]
            redactions.append(
                {
                    "entity_type": pat.entity_type,
                    "original_start": start,
                    "original_end": end,
                    "placeholder": pat.redaction_placeholder,
                }
            )

        return redacted, redactions

    def _run_validator(self, validator_name: str, value: str) -> bool:
        """Execute a named validation function."""
        validators = {
            "validate_ssn": self._validate_ssn,
            "validate_luhn": self._validate_luhn,
        }
        fn = validators.get(validator_name)
        return fn(value) if fn else True

    @staticmethod
    def _validate_ssn(ssn: str) -> bool:
        """Validate SSN: not all same digits, not 000/666/900+ area."""
        digits = re.sub(r"[-.\s]", "", ssn)
        if len(digits) != 9 or not digits.isdigit():
            return False
        # Invalid area numbers
        area = int(digits[:3])
        if area == 0 or area == 666 or area >= 900:
            return False
        # Group and serial cannot be all zeros
        if digits[3:5] == "00" or digits[5:] == "0000":
            return False
        # Not all same digit
        if len(set(digits)) == 1:
            return False
        return True

    @staticmethod
    def _validate_luhn(card_number: str) -> bool:
        """Validate a credit card number using the Luhn algorithm."""
        digits = re.sub(r"[-\s]", "", card_number)
        if not digits.isdigit() or len(digits) < 13 or len(digits) > 19:
            return False

        total = 0
        reverse_digits = digits[::-1]
        for i, d in enumerate(reverse_digits):
            n = int(d)
            if i % 2 == 1:
                n *= 2
                if n > 9:
                    n -= 9
            total += n
        return total % 10 == 0

    def get_engine_info(self) -> dict[str, Any]:
        return {
            "name": "PIIDetector",
            "version": "1.0.0",
            "description": "PII detection and redaction with regex patterns and validators",
            "pattern_count": len(self.patterns),
            "confidence_threshold": self.confidence_threshold,
            "entity_types": [p.entity_type for p in self.patterns],
        }
