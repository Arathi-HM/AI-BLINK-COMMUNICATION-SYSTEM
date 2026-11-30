"""Unit tests for the AI-assisted communication prediction module."""

import pytest
from app.prediction import (
    ContextCategory,
    DeterministicRuleProvider,
    MockAIProvider,
    PredictionContext,
    PredictionService,
)


def test_prediction_example1_i_need():
    """Verify requirement Example 1: 'I need' -> Water, Medicine, Help."""
    service = PredictionService()
    ctx = PredictionContext(current_text="I need")
    res = service.get_suggestions(ctx)

    texts = [s.text for s in res.suggestions]
    assert "Water" in texts
    assert "Medicine" in texts
    assert "Help" in texts
    assert res.fallback_used is True  # Deterministic fallback used
    assert res.latency_ms < 15.0


def test_prediction_example2_i_am():
    """Verify requirement Example 2: 'I am' -> in pain, thirsty, cold, tired."""
    service = PredictionService()
    ctx = PredictionContext(current_text="I am")
    res = service.get_suggestions(ctx)

    texts = [s.text for s in res.suggestions]
    assert "in pain" in texts
    assert "thirsty" in texts
    assert "cold" in texts
    assert "tired" in texts


def test_partial_word_autocomplete():
    """Verify partial word prefix autocompletion."""
    service = PredictionService()

    # "wat" -> water
    res1 = service.get_suggestions(PredictionContext(current_text="wat"))
    assert res1.suggestions[0].text == "water"

    # "med" -> medicine
    res2 = service.get_suggestions(PredictionContext(current_text="med"))
    assert res2.suggestions[0].text == "medicine"

    # "pai" -> pain
    res3 = service.get_suggestions(PredictionContext(current_text="pai"))
    assert res3.suggestions[0].text == "pain"


def test_category_context_defaults():
    """Verify default suggestions based on category when text is empty."""
    service = PredictionService()

    # NEEDS Category
    res_needs = service.get_suggestions(PredictionContext(current_text="", category=ContextCategory.NEEDS))
    needs_texts = [s.text for s in res_needs.suggestions]
    assert "Water" in needs_texts
    assert "Food" in needs_texts

    # HEALTH Category
    res_health = service.get_suggestions(PredictionContext(current_text="", category=ContextCategory.HEALTH))
    health_texts = [s.text for s in res_health.suggestions]
    assert "Pain" in health_texts
    assert "Uncomfortable" in health_texts


def test_pluggable_ai_provider_success():
    """Verify pluggable AI provider integration when healthy."""
    mock_ai = MockAIProvider(simulate_failure=False)
    service = PredictionService(primary_provider=mock_ai)

    ctx = PredictionContext(current_text="I need")
    res = service.get_suggestions(ctx)

    assert res.fallback_used is False
    assert res.provider_used == mock_ai.name
    assert len(res.suggestions) >= 3


def test_ai_unavailable_fallback_resiliency():
    """Verify seamless fallback to deterministic rules when primary AI model fails or times out."""
    failing_ai = MockAIProvider(simulate_failure=True)
    service = PredictionService(primary_provider=failing_ai)

    ctx = PredictionContext(current_text="I am")
    res = service.get_suggestions(ctx)

    # Must seamlessly return deterministic rules without raising an exception!
    assert res.fallback_used is True
    assert "in pain" in [s.text for s in res.suggestions]
    assert res.latency_ms < 20.0


def test_privacy_and_non_medical_sanitization():
    """Verify strict textual isolation (no camera image input) and medical claim sanitization."""
    service = PredictionService()
    ctx = PredictionContext(current_text="I need")
    res = service.get_suggestions(ctx)

    # Ensure context contains no image or video data
    assert not hasattr(ctx, "frame")
    assert not hasattr(ctx, "image")

    # Ensure output suggestions do not contain diagnostic terms
    for s in res.suggestions:
        assert "diagnosis" not in s.text.lower()
        assert "prescription" not in s.text.lower()
