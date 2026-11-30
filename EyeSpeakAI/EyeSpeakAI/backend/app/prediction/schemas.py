"""Schemas for AI-assisted communication prediction and suggestion items."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class ContextCategory(str, Enum):
    """Communication context category for prediction weighting."""

    GENERAL = "GENERAL"
    NEEDS = "NEEDS"
    HEALTH = "HEALTH"
    COMMUNICATION = "COMMUNICATION"
    EMERGENCY = "EMERGENCY"


@dataclass
class PredictionContext:
    """Input contextual record for generating communication suggestions."""

    current_text: str = ""                       # Current composed text buffer
    recent_tokens: List[str] = field(default_factory=list) # Token history of current message
    previous_messages: List[str] = field(default_factory=list) # Recent historical messages
    patient_preferences: Dict[str, Any] = field(default_factory=dict) # Preferred topics/terms
    category: ContextCategory = ContextCategory.GENERAL
    time_of_day: str = "day"                     # "morning", "afternoon", "evening", "night"


@dataclass
class SuggestionItem:
    """Individual predictive word or phrase recommendation."""

    id: str
    text: str                                    # Suggested insertion phrase (e.g. "water", "in pain")
    spoken_text: str                             # Polished sentence preview
    confidence: float                            # Confidence rating [0.0 to 1.0]
    source: str = "deterministic"                # "deterministic", "ngram_rules", "local_llm"
    category: Optional[str] = None


@dataclass
class PredictionResponse:
    """Aggregated prediction response payload."""

    suggestions: List[SuggestionItem]
    provider_used: str
    latency_ms: float
    fallback_used: bool = False
    context_category: str = "GENERAL"
