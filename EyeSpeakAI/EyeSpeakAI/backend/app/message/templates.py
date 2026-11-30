"""Deterministic Template Expander and Assistive Grammar Engine."""

import re
from typing import Dict, Optional


class TemplateEngine:
    """Deterministic dictionary and grammar rules for converting icons, keywords, and text fragments into natural spoken sentences."""

    # Deterministic phrase mappings for clinical communication icons
    ICON_TEMPLATES: Dict[str, str] = {
        # Daily Needs
        "water": "I need water.",
        "food": "I need food.",
        "medicine": "I need my medicine.",
        "washroom": "I need to use the washroom.",
        "toilet": "I need to use the washroom.",
        "sleep": "I want to sleep.",
        "pillow": "Please adjust my pillow.",
        "blanket": "Please provide a blanket.",

        # Physical Health & Symptoms
        "pain": "I am experiencing pain.",
        "uncomfortable": "I feel uncomfortable.",
        "breathing": "I am having difficulty breathing.",
        "breath": "I am having difficulty breathing.",
        "cold": "I am feeling cold.",
        "hot": "I am feeling hot.",
        "headache": "I have a headache.",
        "dizzy": "I am feeling dizzy.",
        "nausea": "I am feeling nauseous.",

        # Quick Conversational Speech
        "yes": "Yes.",
        "no": "No.",
        "help": "I need help.",
        "caregiver": "Please call the caregiver.",
        "family": "Please call my family.",
        "doctor": "Please contact the doctor.",
        "nurse": "Please call the on-duty nurse.",
        "ok": "Okay.",
        "wait": "Please wait a moment.",

        # Emergency
        "emergency": "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
        "urgent": "Help me immediately!",
    }

    @classmethod
    def expand_icon(cls, icon_key: str, fallback_label: Optional[str] = None) -> str:
        """Expand an icon or keyword identifier into a complete, natural sentence."""
        normalized_key = icon_key.strip().lower()

        # Direct dictionary match
        if normalized_key in cls.ICON_TEMPLATES:
            return cls.ICON_TEMPLATES[normalized_key]

        # Partial token match
        for k, template in cls.ICON_TEMPLATES.items():
            if k in normalized_key:
                return template

        # Fallback to capitalised sentence
        label = fallback_label or icon_key
        return cls.format_sentence(f"I need {label}")

    @classmethod
    def format_sentence(cls, text: str) -> str:
        """Apply grammar formatting: cleans double spaces, capitalizes first character, ensures ending punctuation."""
        cleaned = re.sub(r"\s+", " ", text).strip()
        if not cleaned:
            return ""

        # Capitalize first letter
        if len(cleaned) == 1:
            formatted = cleaned.upper()
        else:
            formatted = cleaned[0].upper() + cleaned[1:]

        # Ensure sentence ending punctuation
        if formatted[-1] not in (".", "!", "?", ":", ";"):
            formatted += "."

        return formatted
