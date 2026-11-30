"""Unit tests for the MessageBuilder service, template engine, and virtual keyboard."""

import pytest
from app.message.builder import MessageBuilder
from app.message.keyboard import KeyType, VirtualKeyboardLayout
from app.message.templates import TemplateEngine


def test_template_engine_exact_mappings():
    """Verify standard icon mappings required by project specifications."""
    assert TemplateEngine.expand_icon("water") == "I need water."
    assert TemplateEngine.expand_icon("Water") == "I need water."
    assert TemplateEngine.expand_icon("medicine") == "I need my medicine."
    assert TemplateEngine.expand_icon("Medicine") == "I need my medicine."
    assert TemplateEngine.expand_icon("pain") == "I am experiencing pain."
    assert TemplateEngine.expand_icon("Pain") == "I am experiencing pain."
    assert TemplateEngine.expand_icon("help") == "I need help."
    assert TemplateEngine.expand_icon("Help") == "I need help."


def test_template_engine_formatting():
    """Verify sentence capitalization and ending punctuation logic."""
    assert TemplateEngine.format_sentence("hello world") == "Hello world."
    assert TemplateEngine.format_sentence("are you there?") == "Are you there?"
    assert TemplateEngine.format_sentence("   emergency!  ") == "Emergency!"
    assert TemplateEngine.format_sentence("") == ""


def test_message_builder_add_icon():
    """Verify adding clinical icons to MessageBuilder expands them into natural sentences."""
    builder = MessageBuilder()
    builder.add_icon("water", label="Water")

    assert builder.get_display_text() == "I need water."
    assert builder.get_spoken_text() == "I need water."
    assert not builder.is_empty()

    # Append second icon
    builder.add_icon("medicine", label="Medicine")
    assert builder.get_display_text() == "I need water. I need my medicine."


def test_message_builder_add_words_and_spaces():
    """Verify adding word tokens automatically handles spacing."""
    builder = MessageBuilder()
    builder.add_word("Please")
    builder.add_word("call")
    builder.add_word("doctor")

    assert builder.get_display_text() == "Please call doctor"
    assert builder.get_spoken_text() == "Please call doctor."


def test_message_builder_add_characters_virtual_keyboard():
    """Verify virtual keyboard letter typing."""
    builder = MessageBuilder()
    for char in ["H", "e", "l", "p", " ", "m", "e"]:
        builder.add_character(char)

    assert builder.get_display_text() == "Help me"
    assert builder.get_spoken_text() == "Help me."


def test_message_builder_delete_character():
    """Verify backspacing single characters."""
    builder = MessageBuilder()
    builder.add_word("Water")
    assert builder.get_display_text() == "Water"

    builder.delete_character()
    assert builder.get_display_text() == "Wate"
    builder.delete_character()
    assert builder.get_display_text() == "Wat"


def test_message_builder_delete_word():
    """Verify deleting the last word boundary."""
    builder = MessageBuilder()
    builder.add_word("I")
    builder.add_word("need")
    builder.add_word("assistance")
    assert builder.get_display_text() == "I need assistance"

    builder.delete_word()
    assert builder.get_display_text() == "I need "
    builder.delete_word()
    assert builder.get_display_text() == "I "


def test_message_builder_clear():
    """Verify clear resets buffer."""
    builder = MessageBuilder()
    builder.add_icon("pain")
    assert not builder.is_empty()

    builder.clear()
    assert builder.get_display_text() == ""
    assert builder.is_empty()


def test_message_builder_undo_stack():
    """Verify undo step-by-step history reversion."""
    builder = MessageBuilder()
    builder.add_word("Step1")
    builder.add_word("Step2")
    builder.add_word("Step3")
    assert builder.get_display_text() == "Step1 Step2 Step3"

    # Undo Step3
    builder.undo()
    assert builder.get_display_text() == "Step1 Step2"

    # Undo Step2
    builder.undo()
    assert builder.get_display_text() == "Step1"

    # Undo Step1
    builder.undo()
    assert builder.get_display_text() == ""


def test_message_builder_confirm_and_cancel():
    """Verify message confirmation and cancellation records."""
    builder = MessageBuilder()
    builder.add_icon("help")

    msg = builder.confirm_message()
    assert msg.is_confirmed is True
    assert msg.is_cancelled is False
    assert msg.spoken_text == "I need help."
    assert msg.confirmed_at is not None

    builder2 = MessageBuilder()
    builder2.add_word("Cancelled")
    msg2 = builder2.cancel_message()
    assert msg2.is_cancelled is True


def test_virtual_keyboard_layout():
    """Verify virtual keyboard layout generates valid key boundaries."""
    keys = VirtualKeyboardLayout.get_default_layout()
    assert len(keys) >= 26

    # Verify key labels contain alphabet
    labels = [k.label for k in keys]
    assert "A" in labels
    assert "Z" in labels
    assert "SPACE" in labels
    assert "DEL" in labels
    assert "CONFIRM" in labels

    # Verify all coordinates are normalized within [0.0, 1.0]
    for k in keys:
        min_x, min_y, max_x, max_y = k.rect
        assert 0.0 <= min_x < max_x <= 1.0
        assert 0.0 <= min_y < max_y <= 1.0
