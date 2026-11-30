"""Local Deterministic Rule-Based & N-Gram Prediction Provider."""

import re
from typing import Dict, List, Tuple

from app.prediction.providers.base import BaseAIProvider
from app.prediction.schemas import ContextCategory, PredictionContext, SuggestionItem


class DeterministicRuleProvider(BaseAIProvider):
    """Local, high-speed, zero-dependency rule & n-gram predictor ensuring instant offline fallback."""

    # Exact N-Gram / Phrase Prefix Rules
    PREFIX_RULES: List[Tuple[str, List[Tuple[str, float]]]] = [
        # Example 1 from requirement: "I need" -> Water, Medicine, Help
        (r"^i\s+need$", [
            ("Water", 0.95),
            ("Medicine", 0.90),
            ("Help", 0.88),
            ("to use the washroom", 0.82),
        ]),

        # Example 2 from requirement: "I am" -> in pain, thirsty, cold, tired
        (r"^i\s+am$", [
            ("in pain", 0.95),
            ("thirsty", 0.90),
            ("cold", 0.88),
            ("tired", 0.85),
            ("uncomfortable", 0.82),
        ]),

        # "I feel" -> uncomfortable, cold, hot, tired
        (r"^i\s+feel$", [
            ("uncomfortable", 0.94),
            ("cold", 0.90),
            ("hot", 0.88),
            ("tired", 0.84),
        ]),

        # "Please" -> call caregiver, adjust pillow, help me
        (r"^please$", [
            ("call caregiver", 0.92),
            ("adjust my pillow", 0.88),
            ("help me", 0.86),
            ("call family", 0.82),
        ]),

        # "I want" -> to sleep, water, food
        (r"^i\s+want$", [
            ("to sleep", 0.94),
            ("water", 0.90),
            ("food", 0.86),
        ]),

        # "Call" -> doctor, nurse, family, caregiver
        (r"^call$", [
            ("doctor", 0.95),
            ("nurse", 0.90),
            ("family", 0.88),
            ("caregiver", 0.85),
        ]),

        # "Feeling" -> cold, hot, dizzy
        (r"^feeling$", [
            ("cold", 0.92),
            ("hot", 0.88),
            ("dizzy", 0.84),
        ]),
    ]

    # Partial Word Autocomplete Dictionary
    AUTOCOMPLETE_DICT: Dict[str, List[str]] = {
        "wat": ["water"],
        "wate": ["water"],
        "med": ["medicine"],
        "medi": ["medicine"],
        "pai": ["pain"],
        "pain": ["pain"],
        "hel": ["help"],
        "help": ["help"],
        "doc": ["doctor"],
        "doct": ["doctor"],
        "nur": ["nurse"],
        "nurs": ["nurse"],
        "col": ["cold"],
        "bre": ["breathing"],
        "breat": ["breathing"],
        "unc": ["uncomfortable"],
        "unco": ["uncomfortable"],
        "foo": ["food"],
        "sle": ["sleep"],
        "pil": ["pillow"],
    }

    # Default category fallback suggestions when input text is empty
    CATEGORY_DEFAULTS: Dict[ContextCategory, List[Tuple[str, float]]] = {
        ContextCategory.NEEDS: [
            ("Water", 0.95),
            ("Food", 0.90),
            ("Medicine", 0.88),
            ("Help", 0.85),
        ],
        ContextCategory.HEALTH: [
            ("Pain", 0.95),
            ("Uncomfortable", 0.90),
            ("Breathing difficulty", 0.88),
            ("Feeling cold", 0.85),
        ],
        ContextCategory.COMMUNICATION: [
            ("Yes", 0.95),
            ("No", 0.90),
            ("Help", 0.88),
            ("Call caregiver", 0.85),
        ],
        ContextCategory.EMERGENCY: [
            ("EMERGENCY", 0.99),
            ("Urgent Help", 0.95),
            ("Severe Pain", 0.92),
        ],
        ContextCategory.GENERAL: [
            ("Water", 0.90),
            ("Help", 0.88),
            ("Yes", 0.85),
        ],
    }

    @property
    def name(self) -> str:
        return "Deterministic Rule Engine (N-Gram)"

    def is_available(self) -> bool:
        return True

    def predict(self, context: PredictionContext) -> List[SuggestionItem]:
        """Generate top 3 to 4 suggestions deterministically in <2ms."""
        raw_text = context.current_text.strip()
        normalized_text = re.sub(r"\s+", " ", raw_text.lower()).rstrip(".!?,")

        suggestions: List[SuggestionItem] = []

        # 1. Partial Word Autocomplete Check
        if raw_text and not raw_text.endswith(" "):
            last_word = normalized_text.split(" ")[-1]
            if last_word in self.AUTOCOMPLETE_DICT:
                for match in self.AUTOCOMPLETE_DICT[last_word]:
                    suggestions.append(
                        SuggestionItem(
                            id=f"sug-{len(suggestions)+1}",
                            text=match,
                            spoken_text=f"{raw_text[:-len(last_word)]}{match}",
                            confidence=0.96,
                            source=self.name,
                        )
                    )

        # 2. N-Gram Phrase Prefix Matching
        if not suggestions and normalized_text:
            for pattern, options in self.PREFIX_RULES:
                if re.search(pattern, normalized_text):
                    for phrase, conf in options:
                        # Spoken text preview
                        spoken = f"{raw_text} {phrase}."
                        suggestions.append(
                            SuggestionItem(
                                id=f"sug-{len(suggestions)+1}",
                                text=phrase,
                                spoken_text=spoken,
                                confidence=conf,
                                source=self.name,
                            )
                        )
                    break

        # 3. Last Token / Single Keyword Lookup
        if not suggestions and normalized_text:
            tokens = normalized_text.split(" ")
            last_token = tokens[-1]
            if last_token == "i":
                # "I" -> need, am, want, feel
                options = [("need", 0.92), ("am", 0.90), ("want", 0.85), ("feel", 0.82)]
                for term, conf in options:
                    suggestions.append(
                        SuggestionItem(
                            id=f"sug-{len(suggestions)+1}",
                            text=term,
                            spoken_text=f"{raw_text} {term}",
                            confidence=conf,
                            source=self.name,
                        )
                    )

        # 4. Fallback: Category Defaults
        if not suggestions:
            defaults = self.CATEGORY_DEFAULTS.get(context.category, self.CATEGORY_DEFAULTS[ContextCategory.GENERAL])
            for phrase, conf in defaults:
                spoken = f"I need {phrase}." if context.category == ContextCategory.NEEDS else f"{phrase}."
                suggestions.append(
                    SuggestionItem(
                        id=f"sug-{len(suggestions)+1}",
                        text=phrase,
                        spoken_text=spoken,
                        confidence=conf,
                        source=self.name,
                    )
                )

        # Return top 3-4 suggestions
        return suggestions[:4]
