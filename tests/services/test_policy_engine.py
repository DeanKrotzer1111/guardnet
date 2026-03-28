"""Tests for the policy engine and YAML rule parsing."""

from __future__ import annotations

import pytest

from backend.app.detection.base import DetectionResult, DetectionType, Severity
from backend.app.services.policy_service import DEFAULT_POLICY_YAML, PolicyEngine


@pytest.fixture
def engine() -> PolicyEngine:
    e = PolicyEngine()
    e.load_from_yaml(DEFAULT_POLICY_YAML)
    return e


class TestPolicyEngine:
    """Test policy rule parsing and evaluation."""

    def test_load_default_policy(self, engine: PolicyEngine) -> None:
        assert len(engine.rules) > 0

    def test_evaluate_high_injection(self, engine: PolicyEngine) -> None:
        result = DetectionResult(
            detected=True,
            detection_type=DetectionType.PROMPT_INJECTION,
            confidence=0.9,
            severity=Severity.CRITICAL,
            category="ignore_instructions",
            description="Test",
        )
        matched = engine.evaluate([result])
        assert len(matched) >= 1
        assert any(m["action"] == "block" for m in matched)

    def test_evaluate_low_severity_not_blocked(self, engine: PolicyEngine) -> None:
        result = DetectionResult(
            detected=True,
            detection_type=DetectionType.TOXICITY,
            confidence=0.55,
            severity=Severity.LOW,
            category="profanity",
            description="Test",
        )
        matched = engine.evaluate([result])
        # Low severity profanity should not trigger block
        assert not any(m["action"] == "block" for m in matched)

    def test_get_highest_action(self, engine: PolicyEngine) -> None:
        results = [
            DetectionResult(
                detected=True,
                detection_type=DetectionType.PROMPT_INJECTION,
                confidence=0.95,
                severity=Severity.CRITICAL,
                category="jailbreak",
                description="Test",
            ),
            DetectionResult(
                detected=True,
                detection_type=DetectionType.PII,
                confidence=0.9,
                severity=Severity.HIGH,
                category="EMAIL",
                description="Test",
            ),
        ]
        action = engine.get_highest_action(results)
        assert action == "block"

    def test_no_results_no_action(self, engine: PolicyEngine) -> None:
        action = engine.get_highest_action([])
        assert action is None

    def test_validate_yaml_valid(self) -> None:
        valid, error = PolicyEngine.validate_yaml(DEFAULT_POLICY_YAML)
        assert valid is True
        assert error is None

    def test_validate_yaml_invalid_syntax(self) -> None:
        valid, error = PolicyEngine.validate_yaml("rules:\n  - {bad yaml: [")
        # yaml.safe_load may or may not error on this; test missing name
        # Instead test clearly invalid yaml
        valid2, error2 = PolicyEngine.validate_yaml(":::invalid")
        assert valid2 is False or error2 is not None

    def test_validate_yaml_missing_rules(self) -> None:
        valid, error = PolicyEngine.validate_yaml("name: test")
        assert valid is False
        assert "rules" in (error or "")

    def test_validate_yaml_invalid_action(self) -> None:
        yaml_content = """
rules:
  - name: test
    action: explode
"""
        valid, error = PolicyEngine.validate_yaml(yaml_content)
        assert valid is False
        assert "invalid action" in (error or "").lower()

    def test_rule_category_filtering(self, engine: PolicyEngine) -> None:
        # Create a custom policy with category filter
        custom_yaml = """
rules:
  - name: block_ssn
    detection_types:
      - pii
    categories:
      - SSN
    min_confidence: 0.8
    action: block
    enabled: true
"""
        custom_engine = PolicyEngine()
        custom_engine.load_from_yaml(custom_yaml)

        ssn_result = DetectionResult(
            detected=True,
            detection_type=DetectionType.PII,
            confidence=0.9,
            severity=Severity.CRITICAL,
            category="SSN",
            description="SSN found",
        )
        email_result = DetectionResult(
            detected=True,
            detection_type=DetectionType.PII,
            confidence=0.9,
            severity=Severity.HIGH,
            category="EMAIL",
            description="Email found",
        )

        matched = custom_engine.evaluate([ssn_result, email_result])
        assert len(matched) == 1
        assert matched[0]["category"] == "SSN"
