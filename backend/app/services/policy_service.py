"""Content policy engine: YAML-based rule parsing and evaluation."""

from __future__ import annotations

from typing import Any

import yaml

from backend.app.detection.base import DetectionResult, Severity


class PolicyRule:
    """Parsed policy rule from YAML definition."""

    def __init__(self, rule_data: dict[str, Any]) -> None:
        self.name: str = rule_data.get("name", "unnamed_rule")
        self.detection_types: list[str] = rule_data.get("detection_types", [])
        self.min_severity: str = rule_data.get("min_severity", "low")
        self.min_confidence: float = rule_data.get("min_confidence", 0.5)
        self.action: str = rule_data.get("action", "flag")
        self.categories: list[str] = rule_data.get("categories", [])
        self.enabled: bool = rule_data.get("enabled", True)

    def matches(self, result: DetectionResult) -> bool:
        """Check if a detection result matches this rule."""
        if not self.enabled:
            return False

        # Check detection type
        if self.detection_types and result.detection_type.value not in self.detection_types:
            return False

        # Check category
        if self.categories and result.category not in self.categories:
            return False

        # Check confidence
        if result.confidence < self.min_confidence:
            return False

        # Check severity
        severity_order = {"low": 0, "medium": 1, "high": 2, "critical": 3}
        if severity_order.get(result.severity.value, 0) < severity_order.get(
            self.min_severity, 0
        ):
            return False

        return True


class PolicyEngine:
    """Evaluates detection results against a set of configurable policy rules."""

    def __init__(self) -> None:
        self.rules: list[PolicyRule] = []

    def load_from_yaml(self, yaml_content: str) -> None:
        """Parse YAML policy definition and load rules."""
        data = yaml.safe_load(yaml_content)
        if not data or "rules" not in data:
            return

        self.rules = [PolicyRule(rule) for rule in data["rules"]]

    def evaluate(
        self, results: list[DetectionResult]
    ) -> list[dict[str, Any]]:
        """Evaluate detection results against all loaded policy rules.

        Returns a list of matched rules with their actions.
        """
        matched: list[dict[str, Any]] = []

        for result in results:
            for rule in self.rules:
                if rule.matches(result):
                    matched.append(
                        {
                            "rule_name": rule.name,
                            "action": rule.action,
                            "detection_type": result.detection_type.value,
                            "category": result.category,
                            "confidence": result.confidence,
                            "severity": result.severity.value,
                        }
                    )

        return matched

    def get_highest_action(self, results: list[DetectionResult]) -> str | None:
        """Return the most severe action triggered by the detection results."""
        matched = self.evaluate(results)
        if not matched:
            return None

        action_priority = {"flag": 0, "alert": 1, "redact": 2, "block": 3}
        highest = max(matched, key=lambda m: action_priority.get(m["action"], 0))
        return highest["action"]

    @staticmethod
    def validate_yaml(yaml_content: str) -> tuple[bool, str | None]:
        """Validate YAML policy syntax and structure."""
        try:
            data = yaml.safe_load(yaml_content)
        except yaml.YAMLError as e:
            return False, f"Invalid YAML: {e}"

        if not isinstance(data, dict):
            return False, "Policy must be a YAML mapping"

        if "rules" not in data:
            return False, "Policy must contain a 'rules' key"

        if not isinstance(data["rules"], list):
            return False, "'rules' must be a list"

        valid_actions = {"flag", "block", "redact", "alert"}
        valid_severities = {"low", "medium", "high", "critical"}

        for i, rule in enumerate(data["rules"]):
            if not isinstance(rule, dict):
                return False, f"Rule {i} must be a mapping"
            if "name" not in rule:
                return False, f"Rule {i} missing 'name'"
            if "action" in rule and rule["action"] not in valid_actions:
                return False, f"Rule {i} has invalid action '{rule['action']}'"
            if "min_severity" in rule and rule["min_severity"] not in valid_severities:
                return False, f"Rule {i} has invalid min_severity '{rule['min_severity']}'"

        return True, None


# Default policy YAML template
DEFAULT_POLICY_YAML = """
# GuardNet Content Safety Policy
# Edit this YAML to customize detection rules

rules:
  - name: block_prompt_injection
    detection_types:
      - prompt_injection
    min_severity: high
    min_confidence: 0.8
    action: block
    enabled: true

  - name: alert_on_pii
    detection_types:
      - pii
    min_severity: high
    min_confidence: 0.85
    action: alert
    enabled: true

  - name: redact_pii_medium
    detection_types:
      - pii
    min_severity: medium
    min_confidence: 0.7
    action: redact
    enabled: true

  - name: block_toxic_content
    detection_types:
      - toxicity
    min_severity: critical
    min_confidence: 0.8
    action: block
    enabled: true

  - name: flag_toxicity
    detection_types:
      - toxicity
    min_severity: medium
    min_confidence: 0.6
    action: flag
    enabled: true

  - name: flag_hallucination
    detection_types:
      - hallucination
    min_severity: medium
    min_confidence: 0.6
    action: flag
    enabled: true
""".strip()
