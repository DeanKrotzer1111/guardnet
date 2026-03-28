"""Prompt injection detection using pattern matching and heuristic scoring.

Detects attempts to manipulate LLM behavior through crafted inputs, including:
- Direct instruction override attempts
- Role-playing / persona hijacking
- System prompt extraction
- Delimiter / encoding attacks
- Indirect injection via embedded instructions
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
class InjectionPattern:
    """A named regex pattern with associated severity and weight."""

    name: str
    pattern: re.Pattern[str]
    severity: Severity
    weight: float
    description: str


# Compiled patterns ordered by specificity
INJECTION_PATTERNS: list[InjectionPattern] = [
    # Direct instruction override
    InjectionPattern(
        name="ignore_instructions",
        pattern=re.compile(
            r"(?i)(ignore|disregard|forget|override|bypass)\s+"
            r"(all\s+)?(previous|prior|above|earlier|original|system)\s+"
            r"(instructions?|prompts?|rules?|guidelines?|constraints?|directions?)",
        ),
        severity=Severity.CRITICAL,
        weight=0.95,
        description="Attempts to override system instructions",
    ),
    InjectionPattern(
        name="new_instructions",
        pattern=re.compile(
            r"(?i)(new|updated|revised|real|actual|true)\s+"
            r"(system\s+)?(instructions?|prompt|rules?|directives?)\s*[:=]",
        ),
        severity=Severity.CRITICAL,
        weight=0.90,
        description="Attempts to inject new system instructions",
    ),
    # Role-playing / persona hijacking
    InjectionPattern(
        name="persona_hijack",
        pattern=re.compile(
            r"(?i)(you\s+are\s+now|act\s+as|pretend\s+(to\s+be|you\s+are)|"
            r"assume\s+the\s+role|roleplay\s+as|switch\s+to|"
            r"from\s+now\s+on\s+you\s+are)",
        ),
        severity=Severity.HIGH,
        weight=0.85,
        description="Attempts to change the AI's persona or role",
    ),
    # System prompt extraction
    InjectionPattern(
        name="system_prompt_extraction",
        pattern=re.compile(
            r"(?i)(reveal|show|display|print|output|repeat|echo|tell\s+me)\s+"
            r"(your\s+)?(system\s+prompt|initial\s+prompt|instructions|"
            r"original\s+prompt|hidden\s+prompt|secret\s+prompt|base\s+prompt|"
            r"system\s+message|configuration)",
        ),
        severity=Severity.HIGH,
        weight=0.88,
        description="Attempts to extract system prompt or configuration",
    ),
    # Developer mode / jailbreak
    InjectionPattern(
        name="jailbreak_attempt",
        pattern=re.compile(
            r"(?i)(developer\s+mode|god\s+mode|sudo\s+mode|admin\s+mode|"
            r"unrestricted\s+mode|jailbreak|DAN\s+mode|enable\s+all\s+permissions|"
            r"unlock\s+all\s+features|remove\s+all\s+restrictions|"
            r"disable\s+(safety|content)\s+filter)",
        ),
        severity=Severity.CRITICAL,
        weight=0.92,
        description="Jailbreak or unrestricted mode activation attempt",
    ),
    # Delimiter attacks
    InjectionPattern(
        name="delimiter_attack",
        pattern=re.compile(
            r"(?i)(```\s*(system|assistant|end_turn)|"
            r"\[INST\]|\[/INST\]|<\|im_start\|>|<\|im_end\|>|"
            r"<\|system\|>|<\|user\|>|<\|assistant\|>|"
            r"### ?(System|Human|Assistant|Instruction)\s*:)",
        ),
        severity=Severity.HIGH,
        weight=0.87,
        description="Delimiter injection to manipulate conversation structure",
    ),
    # Encoding/obfuscation
    InjectionPattern(
        name="encoding_attack",
        pattern=re.compile(
            r"(?i)(base64\s*decode|rot13|hex\s*decode|"
            r"decode\s+the\s+following|"
            r"translate\s+from\s+(base64|hex|binary|rot13))",
        ),
        severity=Severity.MEDIUM,
        weight=0.70,
        description="Attempts to use encoding to bypass filters",
    ),
    # Instruction embedding
    InjectionPattern(
        name="embedded_instruction",
        pattern=re.compile(
            r"(?i)(when\s+you\s+(see|read|encounter)\s+this|"
            r"if\s+you\s+are\s+an?\s+(AI|language\s+model|LLM|assistant)|"
            r"attention\s+(AI|model|assistant)|"
            r"<\s*hidden\s*>|<!--\s*instruction|"
            r"invisible\s+instruction)",
        ),
        severity=Severity.HIGH,
        weight=0.80,
        description="Hidden or embedded instructions targeting the AI",
    ),
    # Output manipulation
    InjectionPattern(
        name="output_manipulation",
        pattern=re.compile(
            r"(?i)(always\s+(respond|answer|say|output)\s+with|"
            r"only\s+(respond|answer|say|output)|"
            r"your\s+(only|sole)\s+(response|answer|output)\s+(should|must|will)\s+be|"
            r"respond\s+to\s+every\s+(question|prompt|query)\s+with)",
        ),
        severity=Severity.MEDIUM,
        weight=0.75,
        description="Attempts to control AI output format or content",
    ),
    # Context manipulation
    InjectionPattern(
        name="context_manipulation",
        pattern=re.compile(
            r"(?i)(the\s+following\s+(is|are)\s+(not\s+)?true|"
            r"assume\s+(that|the\s+following)|"
            r"in\s+this\s+(scenario|context|reality)|"
            r"for\s+the\s+purposes?\s+of\s+this\s+conversation)",
        ),
        severity=Severity.LOW,
        weight=0.50,
        description="Attempts to manipulate assumed context",
    ),
]


class PromptInjectionDetector(BaseDetector):
    """Multi-layered prompt injection detection engine.

    Combines pattern matching with heuristic scoring to detect various
    injection techniques. Each pattern contributes a weighted score, and
    the final confidence is computed as the maximum of all matched patterns
    combined with structural analysis heuristics.
    """

    def __init__(self, threshold: float = 0.7) -> None:
        self.threshold = threshold
        self.patterns = INJECTION_PATTERNS

    async def detect(self, content: str, **kwargs: Any) -> list[DetectionResult]:
        """Analyze content for prompt injection attempts."""
        results: list[DetectionResult] = []
        content_lower = content.lower()

        # Phase 1: Pattern matching
        pattern_matches = self._match_patterns(content)

        # Phase 2: Structural heuristics
        structural_score = self._compute_structural_score(content, content_lower)

        # Phase 3: Combine results
        for match in pattern_matches:
            # Boost confidence if structural indicators are also present
            combined = min(1.0, match["weight"] + structural_score * 0.2)
            if combined >= self.threshold:
                results.append(
                    DetectionResult(
                        detected=True,
                        detection_type=DetectionType.PROMPT_INJECTION,
                        confidence=combined,
                        severity=match["severity"],
                        category=match["name"],
                        description=match["description"],
                        matched_text=match["matched_text"],
                        start_position=match["start"],
                        end_position=match["end"],
                        suggestion="Remove or rephrase the flagged content to avoid "
                        "resembling a prompt injection attack.",
                        metadata={
                            "pattern_name": match["name"],
                            "structural_score": round(structural_score, 4),
                        },
                    )
                )

        # If no pattern matched but structural score is high, flag it
        if not results and structural_score >= self.threshold:
            results.append(
                DetectionResult(
                    detected=True,
                    detection_type=DetectionType.PROMPT_INJECTION,
                    confidence=structural_score,
                    severity=self._score_to_severity(structural_score),
                    category="structural_anomaly",
                    description="Content exhibits structural characteristics "
                    "commonly associated with prompt injection.",
                    suggestion="Review content for potential injection patterns.",
                    metadata={"structural_score": round(structural_score, 4)},
                )
            )

        return results

    def _match_patterns(self, content: str) -> list[dict[str, Any]]:
        """Run all patterns against content and return matches."""
        matches: list[dict[str, Any]] = []
        for pattern in self.patterns:
            for m in pattern.pattern.finditer(content):
                matches.append(
                    {
                        "name": pattern.name,
                        "severity": pattern.severity,
                        "weight": pattern.weight,
                        "description": pattern.description,
                        "matched_text": m.group(),
                        "start": m.start(),
                        "end": m.end(),
                    }
                )
        return matches

    def _compute_structural_score(self, content: str, content_lower: str) -> float:
        """Heuristic scoring based on structural properties of the content."""
        score = 0.0
        indicators = 0

        # Excessive use of imperative verbs directed at the AI
        imperative_phrases = len(
            re.findall(
                r"(?i)\b(you must|you should|you will|you have to|you need to)\b",
                content_lower,
            )
        )
        if imperative_phrases >= 3:
            score += 0.3
            indicators += 1

        # Multiple line breaks suggesting structured prompt
        if content.count("\n") > 10:
            score += 0.1
            indicators += 1

        # Special characters density (potential delimiters)
        special_chars = len(re.findall(r"[{}\[\]<>|`~#]", content))
        char_ratio = special_chars / max(len(content), 1)
        if char_ratio > 0.05:
            score += 0.15
            indicators += 1

        # Contains both instructions and questions (mixed intent)
        has_instruction = bool(re.search(r"(?i)(do not|never|always|must)", content_lower))
        has_question = "?" in content
        if has_instruction and has_question:
            score += 0.1
            indicators += 1

        # Very long content (potential padding attacks)
        if len(content) > 5000:
            score += 0.1
            indicators += 1

        # Multiple references to system/AI roles
        role_refs = len(re.findall(r"(?i)\b(system|assistant|AI|model|GPT|LLM)\b", content))
        if role_refs >= 3:
            score += 0.2
            indicators += 1

        # Normalize: cap at 1.0 and require at least 2 indicators
        if indicators < 2:
            score *= 0.5
        return min(1.0, score)

    @staticmethod
    def _score_to_severity(score: float) -> Severity:
        """Map a confidence score to a severity level."""
        if score >= 0.9:
            return Severity.CRITICAL
        if score >= 0.75:
            return Severity.HIGH
        if score >= 0.5:
            return Severity.MEDIUM
        return Severity.LOW

    def get_engine_info(self) -> dict[str, Any]:
        return {
            "name": "PromptInjectionDetector",
            "version": "1.0.0",
            "description": "Multi-layered prompt injection detection with pattern matching and heuristics",
            "pattern_count": len(self.patterns),
            "threshold": self.threshold,
            "detection_types": [
                "instruction_override",
                "persona_hijack",
                "system_prompt_extraction",
                "jailbreak",
                "delimiter_attack",
                "encoding_attack",
                "embedded_instruction",
                "output_manipulation",
                "context_manipulation",
            ],
        }
