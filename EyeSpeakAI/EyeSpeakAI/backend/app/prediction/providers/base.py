"""Abstract Base Class for Replaceable AI & Deterministic Prediction Providers."""

from abc import ABC, abstractmethod
from typing import List

from app.prediction.schemas import PredictionContext, SuggestionItem


class BaseAIProvider(ABC):
    """Abstract replaceable interface for communication prediction providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable provider name identifier."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if provider is available and healthy."""
        pass

    @abstractmethod
    def predict(self, context: PredictionContext) -> List[SuggestionItem]:
        """Generate top predicted words or phrases given communication context.

        Args:
            context: PredictionContext with active text, category, and historical preferences.

        Returns:
            List[SuggestionItem]: Top 3 to 4 ranked suggestions.
        """
        pass
