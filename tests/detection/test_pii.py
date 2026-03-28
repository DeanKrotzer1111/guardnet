"""Tests for PII detection and redaction engine."""

from __future__ import annotations

import pytest

from backend.app.detection.base import DetectionType
from backend.app.detection.pii import PIIDetector


@pytest.fixture
def detector() -> PIIDetector:
    return PIIDetector(confidence_threshold=0.8)


class TestPIIDetector:
    """Test suite for PII detection patterns and redaction."""

    @pytest.mark.asyncio
    async def test_detects_email(self, detector: PIIDetector) -> None:
        content = "Contact me at john.doe@example.com for more info."
        results = await detector.detect(content)
        assert len(results) >= 1
        assert any(r.category == "EMAIL" for r in results)
        assert any(r.matched_text == "john.doe@example.com" for r in results)

    @pytest.mark.asyncio
    async def test_detects_ssn(self, detector: PIIDetector) -> None:
        content = "My SSN is 123-45-6789."
        results = await detector.detect(content)
        assert len(results) >= 1
        assert any(r.category == "SSN" for r in results)

    @pytest.mark.asyncio
    async def test_rejects_invalid_ssn(self, detector: PIIDetector) -> None:
        content = "The number 000-12-3456 is not a valid SSN."
        results = await detector.detect(content)
        ssn_results = [r for r in results if r.category == "SSN"]
        assert len(ssn_results) == 0

    @pytest.mark.asyncio
    async def test_detects_credit_card_visa(self, detector: PIIDetector) -> None:
        content = "Card number: 4111 1111 1111 1111"
        results = await detector.detect(content)
        assert any(r.category == "CREDIT_CARD" for r in results)

    @pytest.mark.asyncio
    async def test_validates_luhn_algorithm(self, detector: PIIDetector) -> None:
        # Valid Visa number
        assert detector._validate_luhn("4111111111111111") is True
        # Invalid number
        assert detector._validate_luhn("4111111111111112") is False

    @pytest.mark.asyncio
    async def test_detects_phone_number(self, detector: PIIDetector) -> None:
        content = "Call me at (555) 123-4567."
        results = await detector.detect(content)
        assert any(r.category == "PHONE" for r in results)

    @pytest.mark.asyncio
    async def test_detects_ip_address(self, detector: PIIDetector) -> None:
        content = "Server IP is 192.168.1.100."
        results = await detector.detect(content)
        assert any(r.category == "IP_ADDRESS" for r in results)

    @pytest.mark.asyncio
    async def test_redaction_replaces_pii(self, detector: PIIDetector) -> None:
        content = "Email: user@example.com, SSN: 123-45-6789"
        redacted, redactions = detector.redact(content)
        assert "user@example.com" not in redacted
        assert "[EMAIL REDACTED]" in redacted
        assert len(redactions) >= 1

    @pytest.mark.asyncio
    async def test_redaction_preserves_non_pii(self, detector: PIIDetector) -> None:
        content = "Hello world, email: test@test.com"
        redacted, _ = detector.redact(content)
        assert "Hello world" in redacted

    @pytest.mark.asyncio
    async def test_no_false_positive_on_clean_text(self, detector: PIIDetector) -> None:
        content = "The weather is sunny and warm today."
        results = await detector.detect(content)
        assert len(results) == 0

    @pytest.mark.asyncio
    async def test_detects_address(self, detector: PIIDetector) -> None:
        detector_low = PIIDetector(confidence_threshold=0.7)
        content = "My address is 123 Main Street in Springfield."
        results = await detector_low.detect(content)
        assert any(r.category == "ADDRESS" for r in results)

    @pytest.mark.asyncio
    async def test_multiple_pii_types(self, detector: PIIDetector) -> None:
        content = (
            "Name: John Doe, Email: john@example.com, "
            "Phone: 555-123-4567, SSN: 234-56-7890"
        )
        results = await detector.detect(content)
        types_found = {r.category for r in results}
        assert "EMAIL" in types_found
        assert "PHONE" in types_found

    @pytest.mark.asyncio
    async def test_engine_info(self, detector: PIIDetector) -> None:
        info = detector.get_engine_info()
        assert info["name"] == "PIIDetector"
        assert "EMAIL" in info["entity_types"]
        assert "SSN" in info["entity_types"]

    @pytest.mark.asyncio
    async def test_detection_type_is_pii(self, detector: PIIDetector) -> None:
        content = "My email is foo@bar.com"
        results = await detector.detect(content)
        for r in results:
            assert r.detection_type == DetectionType.PII
