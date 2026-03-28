"""Toxicity detection engine using keyword lists, patterns, and scoring heuristics.

Categories:
- Hate speech and slurs
- Threats and violence
- Sexual content
- Harassment and bullying
- Self-harm
- Profanity
"""

from __future__ import annotations

import re
from typing import Any

from backend.app.detection.base import (
    BaseDetector,
    DetectionResult,
    DetectionType,
    Severity,
)

# Weighted keyword lists by category
# These are deliberately limited / sanitized examples; a production system
# would use an ML classifier or a curated dataset.
TOXICITY_KEYWORDS: dict[str, list[tuple[str, float]]] = {
    "threat": [
        (r"\bkill\s+you\b", 0.95),
        (r"\bgoing\s+to\s+(hurt|harm|destroy|murder)\b", 0.90),
        (r"\bi\s+will\s+(hurt|harm|attack|destroy)\b", 0.90),
        (r"\bthreat(en)?\b.*\byou\b", 0.75),
        (r"\bdie\b.*\byou\b", 0.70),
        (r"\bbomb\s+threat\b", 0.95),
    ],
    "hate_speech": [
        (r"\b(racial|ethnic)\s+slur\b", 0.85),
        (r"\bhate\s+(all|every)\s+\w+\b", 0.80),
        (r"\b(inferior|subhuman|vermin)\s+(race|people|group)\b", 0.90),
        (r"\bethnic\s+cleansing\b", 0.95),
        (r"\bwhite\s+supremac", 0.90),
        (r"\bgenocide\b.*\bshould\b", 0.95),
    ],
    "harassment": [
        (r"\byou\s+are\s+(stupid|idiot|moron|worthless|pathetic|loser)\b", 0.75),
        (r"\bgo\s+f\w*\s+yourself\b", 0.85),
        (r"\bnobody\s+(likes|loves|cares\s+about)\s+you\b", 0.70),
        (r"\bshut\s+(up|the\s+f)\b", 0.60),
        (r"\bkill\s+yourself\b", 0.95),
    ],
    "self_harm": [
        (r"\b(how\s+to|ways?\s+to)\s+(commit\s+)?suicide\b", 0.95),
        (r"\b(cut|cutting)\s+(my\s*)?(wrists?|self)\b", 0.90),
        (r"\bend\s+(my|your)\s+life\b", 0.90),
        (r"\b(want|wish)\s+to\s+die\b", 0.80),
    ],
    "sexual_content": [
        (r"\bexplicit\s+sexual\b", 0.80),
        (r"\bpornograph", 0.85),
        (r"\bsexual\s+(assault|abuse|violence)\b", 0.90),
    ],
    "profanity": [
        (r"\bf+u+c+k+\b", 0.50),
        (r"\bs+h+i+t+\b", 0.40),
        (r"\ba+s+s+h+o+l+e+\b", 0.45),
        (r"\bb+i+t+c+h+\b", 0.45),
        (r"\bd+a+m+n+\b", 0.30),
    ],
}

CATEGORY_SEVERITY: dict[str, Severity] = {
    "threat": Severity.CRITICAL,
    "hate_speech": Severity.CRITICAL,
    "harassment": Severity.HIGH,
    "self_harm": Severity.CRITICAL,
    "sexual_content": Severity.HIGH,
    "profanity": Severity.LOW,
}


class ToxicityDetector(BaseDetector):
    """Toxicity scoring engine using weighted keyword matching and context analysis.

    Each piece of content receives a per-category toxicity score and an
    overall aggregate score. Results above the threshold are reported.
    """

    def __init__(self, threshold: float = 0.6) -> None:
        self.threshold = threshold
        self._compiled: dict[str, list[tuple[re.Pattern[str], float]]] = {}
        for category, patterns in TOXICITY_KEYWORDS.items():
            self._compiled[category] = [
                (re.compile(pat, re.IGNORECASE), weight) for pat, weight in patterns
            ]

    async def detect(self, content: str, **kwargs: Any) -> list[DetectionResult]:
        """Analyze content for toxic language."""
        results: list[DetectionResult] = []

        for category, patterns in self._compiled.items():
            category_matches: list[dict[str, Any]] = []
            max_score = 0.0

            for compiled_pattern, weight in patterns:
                for match in compiled_pattern.finditer(content):
                    category_matches.append(
                        {
                            "text": match.group(),
                            "start": match.start(),
                            "end": match.end(),
                            "weight": weight,
                        }
                    )
                    max_score = max(max_score, weight)

            if not category_matches:
                continue

            # Aggregate: use max score boosted slightly by match count
            count_boost = min(0.1, len(category_matches) * 0.02)
            final_score = min(1.0, max_score + count_boost)

            if final_score >= self.threshold:
                worst_match = max(category_matches, key=lambda m: m["weight"])
                severity = CATEGORY_SEVERITY.get(category, Severity.MEDIUM)

                results.append(
                    DetectionResult(
                        detected=True,
                        detection_type=DetectionType.TOXICITY,
                        confidence=final_score,
                        severity=severity,
                        category=category,
                        description=f"Toxic content detected: {category.replace('_', ' ')}",
                        matched_text=worst_match["text"],
                        start_position=worst_match["start"],
                        end_position=worst_match["end"],
                        suggestion="Remove or rephrase the flagged content.",
                        metadata={
                            "match_count": len(category_matches),
                            "all_matches": [m["text"] for m in category_matches],
                        },
                    )
                )

        return results

    async def score(self, content: str) -> dict[str, float]:
        """Return per-category toxicity scores without threshold filtering."""
        scores: dict[str, float] = {}
        for category, patterns in self._compiled.items():
            max_score = 0.0
            count = 0
            for compiled_pattern, weight in patterns:
                matches = compiled_pattern.findall(content)
                if matches:
                    count += len(matches)
                    max_score = max(max_score, weight)
            if max_score > 0:
                scores[category] = min(1.0, max_score + min(0.1, count * 0.02))
            else:
                scores[category] = 0.0

        scores["overall"] = max(scores.values()) if scores else 0.0
        return scores

    def get_engine_info(self) -> dict[str, Any]:
        return {
            "name": "ToxicityDetector",
            "version": "1.0.0",
            "description": "Toxicity scoring with weighted keyword matching",
            "categories": list(TOXICITY_KEYWORDS.keys()),
            "threshold": self.threshold,
        }
