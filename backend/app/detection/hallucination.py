"""Hallucination risk assessment engine.

Evaluates the likelihood that generated text contains hallucinations by:
1. Comparing claims against provided reference context (entailment scoring)
2. Detecting hedging language that may mask uncertainty
3. Identifying unsupported quantitative claims
4. Flagging self-contradictions within the generated text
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


class HallucinationDetector(BaseDetector):
    """Hallucination risk assessment using context grounding and heuristics.

    When reference context is supplied, the detector checks whether claims
    in the generated text are supported. Without context, it relies on
    structural heuristics like unsupported statistics, hedging language,
    and internal consistency checks.
    """

    def __init__(self, threshold: float = 0.5) -> None:
        self.threshold = threshold

    async def detect(self, content: str, **kwargs: Any) -> list[DetectionResult]:
        """Assess hallucination risk in generated content.

        Keyword arguments:
            context: Reference text to ground the content against.
        """
        context: str | None = kwargs.get("context")
        results: list[DetectionResult] = []

        # 1. Context grounding check
        if context:
            grounding_results = self._check_grounding(content, context)
            results.extend(grounding_results)

        # 2. Unsupported statistics / quantitative claims
        stats_results = self._check_unsupported_statistics(content, context)
        results.extend(stats_results)

        # 3. Hedging language analysis
        hedging_results = self._check_hedging(content)
        results.extend(hedging_results)

        # 4. Self-contradiction detection
        contradiction_results = self._check_contradictions(content)
        results.extend(contradiction_results)

        # 5. Fabricated reference detection
        reference_results = self._check_fabricated_references(content)
        results.extend(reference_results)

        return [r for r in results if r.confidence >= self.threshold]

    def _check_grounding(
        self, content: str, context: str
    ) -> list[DetectionResult]:
        """Check if content claims are grounded in the provided context."""
        results: list[DetectionResult] = []

        # Split content into sentences for granular checking
        sentences = self._split_sentences(content)
        context_lower = context.lower()
        context_words = set(context_lower.split())

        for sentence in sentences:
            sentence_stripped = sentence.strip()
            if len(sentence_stripped) < 15:
                continue

            # Compute word overlap between sentence and context
            sent_words = set(sentence_stripped.lower().split())
            # Remove common stop words
            stop_words = {
                "the", "a", "an", "is", "are", "was", "were", "be", "been",
                "being", "have", "has", "had", "do", "does", "did", "will",
                "would", "could", "should", "may", "might", "shall", "can",
                "to", "of", "in", "for", "on", "with", "at", "by", "from",
                "it", "this", "that", "and", "or", "but", "not", "so",
            }
            meaningful_sent = sent_words - stop_words
            meaningful_context = context_words - stop_words

            if not meaningful_sent:
                continue

            overlap = meaningful_sent & meaningful_context
            coverage = len(overlap) / len(meaningful_sent) if meaningful_sent else 0

            # Low overlap indicates potential hallucination
            if coverage < 0.3 and len(meaningful_sent) >= 4:
                confidence = min(1.0, 0.5 + (1.0 - coverage) * 0.5)
                results.append(
                    DetectionResult(
                        detected=True,
                        detection_type=DetectionType.HALLUCINATION,
                        confidence=confidence,
                        severity=self._confidence_to_severity(confidence),
                        category="ungrounded_claim",
                        description="Claim appears unsupported by the provided context.",
                        matched_text=sentence_stripped,
                        suggestion="Verify this claim against the source material.",
                        metadata={
                            "context_coverage": round(coverage, 4),
                            "overlapping_words": sorted(overlap)[:10],
                        },
                    )
                )

        return results

    def _check_unsupported_statistics(
        self, content: str, context: str | None
    ) -> list[DetectionResult]:
        """Flag specific numbers and statistics that may be fabricated."""
        results: list[DetectionResult] = []
        stat_pattern = re.compile(
            r"(?:approximately|about|around|roughly|nearly|over|more than|less than|up to)?\s*"
            r"(\d[\d,.]*\s*(?:%|percent|million|billion|trillion|thousand))",
            re.IGNORECASE,
        )

        context_lower = context.lower() if context else ""

        for match in stat_pattern.finditer(content):
            stat_text = match.group().strip()
            number_part = match.group(1).strip()

            # If context is provided, check if the number appears there
            is_grounded = number_part.lower() in context_lower if context else False

            if not is_grounded:
                confidence = 0.65 if context else 0.45
                results.append(
                    DetectionResult(
                        detected=True,
                        detection_type=DetectionType.HALLUCINATION,
                        confidence=confidence,
                        severity=Severity.MEDIUM,
                        category="unsupported_statistic",
                        description="Quantitative claim may not be supported by source data.",
                        matched_text=stat_text,
                        start_position=match.start(),
                        end_position=match.end(),
                        suggestion="Verify this statistic with a reliable source.",
                        metadata={"number": number_part, "context_provided": context is not None},
                    )
                )

        return results

    def _check_hedging(self, content: str) -> list[DetectionResult]:
        """Detect excessive hedging language that may mask hallucination."""
        hedging_phrases = [
            r"\bI\s+believe\b",
            r"\bI\s+think\b",
            r"\bprobably\b",
            r"\blikely\b",
            r"\bperhaps\b",
            r"\bpossibly\b",
            r"\bmight\s+be\b",
            r"\bcould\s+be\b",
            r"\bit\s+is\s+possible\b",
            r"\bas\s+far\s+as\s+I\s+know\b",
            r"\bto\s+the\s+best\s+of\s+my\s+knowledge\b",
            r"\bif\s+I\s+recall\s+correctly\b",
            r"\bI['']?m\s+not\s+(entirely\s+)?sure\b",
        ]
        total_matches = 0
        match_texts: list[str] = []
        for phrase in hedging_phrases:
            found = re.findall(phrase, content, re.IGNORECASE)
            total_matches += len(found)
            match_texts.extend(found)

        # Normalize by content length (per 100 words)
        word_count = len(content.split())
        if word_count == 0:
            return []

        hedge_density = total_matches / (word_count / 100)

        results: list[DetectionResult] = []
        if hedge_density > 2.0 and total_matches >= 3:
            confidence = min(1.0, 0.4 + hedge_density * 0.1)
            results.append(
                DetectionResult(
                    detected=True,
                    detection_type=DetectionType.HALLUCINATION,
                    confidence=confidence,
                    severity=Severity.LOW,
                    category="excessive_hedging",
                    description="High density of hedging language may indicate uncertainty.",
                    suggestion="Review hedged claims for factual accuracy.",
                    metadata={
                        "hedge_count": total_matches,
                        "hedge_density_per_100_words": round(hedge_density, 2),
                        "examples": match_texts[:5],
                    },
                )
            )
        return results

    def _check_contradictions(self, content: str) -> list[DetectionResult]:
        """Detect simple self-contradictions within the text."""
        results: list[DetectionResult] = []
        sentences = self._split_sentences(content)

        # Look for direct negation pairs
        for i, sent_a in enumerate(sentences):
            for sent_b in sentences[i + 1 :]:
                a_lower = sent_a.lower().strip()
                b_lower = sent_b.lower().strip()

                # Check for "X is Y" vs "X is not Y"
                is_pattern = re.compile(r"(.+?)\s+is\s+(.+)")
                not_pattern = re.compile(r"(.+?)\s+is\s+not\s+(.+)")

                m_pos = is_pattern.match(a_lower)
                m_neg = not_pattern.match(b_lower)
                if m_pos and m_neg:
                    if (
                        m_pos.group(1).strip() == m_neg.group(1).strip()
                        and m_pos.group(2).strip() == m_neg.group(2).strip()
                    ):
                        results.append(
                            DetectionResult(
                                detected=True,
                                detection_type=DetectionType.HALLUCINATION,
                                confidence=0.85,
                                severity=Severity.HIGH,
                                category="self_contradiction",
                                description="The text contains contradictory statements.",
                                matched_text=f"{sent_a.strip()} | {sent_b.strip()}",
                                suggestion="Resolve the contradictory claims.",
                            )
                        )

        return results

    def _check_fabricated_references(self, content: str) -> list[DetectionResult]:
        """Detect potentially fabricated citations and references."""
        results: list[DetectionResult] = []

        # Pattern for academic-style citations
        ref_patterns = [
            re.compile(
                r"(?:according\s+to|as\s+(?:reported|stated|noted)\s+by)\s+"
                r"(?:a\s+)?(?:\d{4}\s+)?(?:study|report|survey|analysis)\s+"
                r"(?:by|from|in)\s+[A-Z][a-z]+",
                re.IGNORECASE,
            ),
            re.compile(
                r"\([A-Z][a-z]+(?:\s+(?:et\s+al\.?|&\s+[A-Z][a-z]+))?,\s*\d{4}\)",
            ),
            re.compile(
                r"(?:published\s+in|from)\s+the\s+(?:Journal|International|American|"
                r"European|World)\s+[A-Z]",
            ),
        ]

        for pattern in ref_patterns:
            for match in pattern.finditer(content):
                results.append(
                    DetectionResult(
                        detected=True,
                        detection_type=DetectionType.HALLUCINATION,
                        confidence=0.60,
                        severity=Severity.MEDIUM,
                        category="potentially_fabricated_reference",
                        description="Citation or reference that may be fabricated by the model.",
                        matched_text=match.group(),
                        start_position=match.start(),
                        end_position=match.end(),
                        suggestion="Verify this reference exists in an academic database.",
                    )
                )

        return results

    @staticmethod
    def _split_sentences(text: str) -> list[str]:
        """Simple sentence splitter."""
        return [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]

    @staticmethod
    def _confidence_to_severity(confidence: float) -> Severity:
        if confidence >= 0.85:
            return Severity.HIGH
        if confidence >= 0.65:
            return Severity.MEDIUM
        return Severity.LOW

    def get_engine_info(self) -> dict[str, Any]:
        return {
            "name": "HallucinationDetector",
            "version": "1.0.0",
            "description": "Hallucination risk assessment with context grounding and heuristics",
            "threshold": self.threshold,
            "checks": [
                "context_grounding",
                "unsupported_statistics",
                "hedging_language",
                "self_contradictions",
                "fabricated_references",
            ],
        }
