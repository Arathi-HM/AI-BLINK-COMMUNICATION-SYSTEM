"""Mock & Local Neural AI Provider for testing pluggable AI architecture."""

import logging
import time
from typing import List

from app.prediction.providers.base import BaseAIProvider
from app.prediction.schemas import PredictionContext, SuggestionItem

logger = logging.getLogger("eyespeak.prediction.mock")


class MockAIProvider(BaseAIProvider):
    """Mock Local Neural Network AI Provider for testing AI integration and fallback mechanisms."""

    def __init__(self, simulate_failure: bool = False, latency_ms: float = 15.0):
        self.simulate_failure = simulate_failure
        self.latency_ms = latency_ms

    @property
    def name(self) -> str:
        return "Local Neural AAC Predictor (v1.0)"

    def is_available(self) -> bool:
        return not self.simulate_failure

    def predict(self, context: PredictionContext) -> List[SuggestionItem]:
        """Generate neural predictions or raise exception if unavailable."""
        if self.simulate_failure:
            raise ConnectionError("Local Neural AI model service is unavailable or timed out.")

        time.sleep(self.latency_ms / 1000.0)

        txt = context.current_text.strip().lower()

        if "need" in txt:
            return [
                SuggestionItem("sug-ai-1", "Water", "I need water.", 0.96, self.name),
                SuggestionItem("sug-ai-2", "Medicine", "I need my medicine.", 0.92, self.name),
                SuggestionItem("sug-ai-3", "Help", "I need help.", 0.89, self.name),
            ]
        elif "am" in txt:
            return [
                SuggestionItem("sug-ai-1", "in pain", "I am in pain.", 0.95, self.name),
                SuggestionItem("sug-ai-2", "thirsty", "I am thirsty.", 0.91, self.name),
                SuggestionItem("sug-ai-3", "cold", "I am cold.", 0.88, self.name),
                SuggestionItem("sug-ai-4", "tired", "I am tired.", 0.85, self.name),
            ]

        return [
            SuggestionItem("sug-ai-1", "Water", "I need water.", 0.90, self.name),
            SuggestionItem("sug-ai-2", "Help", "I need help.", 0.87, self.name),
            SuggestionItem("sug-ai-3", "Caregiver", "Please call the caregiver.", 0.84, self.name),
        ]
