"""Focused tests for PII redaction logic."""

from __future__ import annotations

import pytest

from backend.app.detection.pii import PIIDetector


@pytest.fixture
def detector() -> PIIDetector:
    return PIIDetector(confidence_threshold=0.8)


class TestPIIRedaction:
    """Test PII redaction behavior in detail."""

    def test_redact_single_email(self, detector: PIIDetector) -> None:
        text = "Send to admin@company.com please."
        redacted, redactions = detector.redact(text)
        assert "admin@company.com" not in redacted
        assert "[EMAIL REDACTED]" in redacted
        assert len(redactions) == 1

    def test_redact_multiple_emails(self, detector: PIIDetector) -> None:
        text = "Contact a@b.com or c@d.com."
        redacted, redactions = detector.redact(text)
        assert "a@b.com" not in redacted
        assert "c@d.com" not in redacted
        assert redacted.count("[EMAIL REDACTED]") == 2

    def test_redact_preserves_surrounding_text(self, detector: PIIDetector) -> None:
        text = "Hello John, your email is john@test.com. Thanks!"
        redacted, _ = detector.redact(text)
        assert redacted.startswith("Hello John")
        assert redacted.endswith("Thanks!")

    def test_redact_ssn(self, detector: PIIDetector) -> None:
        text = "SSN: 234-56-7890"
        redacted, _ = detector.redact(text)
        assert "234-56-7890" not in redacted
        assert "[SSN REDACTED]" in redacted

    def test_redact_credit_card(self, detector: PIIDetector) -> None:
        text = "Card: 4111 1111 1111 1111"
        redacted, _ = detector.redact(text)
        assert "4111" not in redacted
        assert "[CREDIT CARD REDACTED]" in redacted

    def test_no_redaction_on_clean_text(self, detector: PIIDetector) -> None:
        text = "No personal information here."
        redacted, redactions = detector.redact(text)
        assert redacted == text
        assert len(redactions) == 0

    def test_redaction_positions_valid(self, detector: PIIDetector) -> None:
        text = "Email: test@example.com"
        _, redactions = detector.redact(text)
        for r in redactions:
            assert r["original_start"] >= 0
            assert r["original_end"] > r["original_start"]

    def test_mixed_pii_redaction(self, detector: PIIDetector) -> None:
        text = "Email: a@b.com, SSN: 123-45-6789, Phone: (555) 123-4567"
        redacted, redactions = detector.redact(text)
        assert "a@b.com" not in redacted
        assert len(redactions) >= 2
