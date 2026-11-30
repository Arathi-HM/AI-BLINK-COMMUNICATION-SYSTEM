"""Prediction Service orchestrating Replaceable AI Providers with Guaranteed Deterministic Fallback."""

import logging
import re
import time
from typing import List, Optional

from app.prediction.providers.base import BaseAIProvider
from app.prediction.providers.deterministic import DeterministicRuleProvider
from app.prediction.schemas import (
    ContextCategory,
    PredictionContext,
    PredictionResponse,
    SuggestionItem,
)

logger = logging.getLogger("eyespeak.prediction.service")


class PredictionService:
    """Orchestrates AI-assisted communication predictions with guaranteed, sub-5ms deterministic fallback."""

    def __init__(self, primary_provider: Optional[BaseAIProvider] = None):
        self.fallback_provider = DeterministicRuleProvider()
        self.primary_provider = primary_provider

    def set_primary_provider(self, provider: Optional[BaseAIProvider]) -> None:
        """Dynamically replace or configure the primary AI prediction provider."""
        self.primary_provider = provider
        name = provider.name if provider else "None"
        logger.info("PredictionService primary provider updated to [%s].", name)

    def get_suggestions(self, context: PredictionContext) -> PredictionResponse:
        """Get top predicted suggestions, attempting primary AI first with instant deterministic fallback.

        Args:
            context: PredictionContext record containing current draft text, category, and historical preferences.

        Returns:
            PredictionResponse: Response containing top 3-4 suggestions, latency metrics, and fallback status.
        """
        start_time = time.perf_counter()
        fallback_used = False
        suggestions: List[SuggestionItem] = []
        provider_name = "None"

        # 1. Attempt Primary AI Provider if configured and available
        if self.primary_provider and self.primary_provider.is_available():
            try:
                provider_name = self.primary_provider.name
                suggestions = self.primary_provider.predict(context)
                logger.debug("Generated %d suggestions from primary AI provider [%s].", len(suggestions), provider_name)
            except Exception as e:
                logger.warning("Primary AI provider [%s] failed or timed out: %s. Falling back to deterministic rules.", provider_name, e)
                fallback_used = True
                suggestions = []

        # 2. Fallback to Deterministic Rule Engine if primary failed, was unavailable, or returned empty
        if not suggestions:
            fallback_used = True
            provider_name = self.fallback_provider.name
            suggestions = self.fallback_provider.predict(context)
            logger.debug("Generated %d suggestions from deterministic fallback engine.", len(suggestions))

        # 3. Sanitize Medical Claims & Enforce Non-Diagnostic Scope
        sanitized_suggestions = self._sanitize_suggestions(suggestions)

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0

        return PredictionResponse(
            suggestions=sanitized_suggestions[:4],
            provider_used=provider_name,
            latency_ms=round(elapsed_ms, 2),
            fallback_used=fallback_used,
            context_category=context.category.value if isinstance(context.category, ContextCategory) else str(context.category),
        )

    def _sanitize_suggestions(self, suggestions: List[SuggestionItem]) -> List[SuggestionItem]:
        """Strip any medical diagnostic or clinical treatment recommendations to ensure assistive scope."""
        forbidden_medical_words = [
            r"\bdiagnos(is|e|ing)\b", r"\bprescr(ibe|iption)\b", r"\bcure\b",
            r"\bdosage\b", r"\btherapy recommendation\b",
        ]
        pattern = re.compile("|".join(forbidden_medical_words), re.IGNORECASE)

        sanitized: List[SuggestionItem] = []
        for sug in suggestions:
            if not pattern.search(sug.text) and not pattern.search(sug.spoken_text):
                sanitized.append(sug)
            else:
                logger.warning("Sanitized forbidden medical term from suggestion: '%s'", sug.text)

        return sanitized
