"""MessageBuilder Service: Stateful message composition engine supporting icons, words, letters, undo, and editing operations."""

import logging
import time
from typing import List, Optional

from app.message.schemas import ComposedMessage, InputType, MessageToken
from app.message.templates import TemplateEngine

logger = logging.getLogger("eyespeak.message.builder")


class MessageBuilder:
    """Stateful message construction engine with full undo history, letter typing, and template expansion."""

    def __init__(self):
        self._current_text: str = ""
        self._tokens: List[MessageToken] = []

        # Undo stack containing previous snapshots of (_current_text, _tokens)
        self._undo_stack: List[tuple[str, List[MessageToken]]] = []
        self._max_undo_depth: int = 30

        self._is_confirmed: bool = False
        self._is_cancelled: bool = False
        self._is_emergency: bool = False
        self._created_at: float = time.time()
        self._confirmed_at: Optional[float] = None

    def _push_undo_snapshot(self) -> None:
        """Save a deep copy of the current state onto the undo stack."""
        snapshot = (self._current_text, list(self._tokens))
        self._undo_stack.append(snapshot)
        if len(self._undo_stack) > self._max_undo_depth:
            self._undo_stack.pop(0)

    # --- 1. Token Input Methods ---

    def add_icon(self, icon_id: str, label: str = "") -> str:
        """Add an icon token and expand into natural sentence."""
        self._push_undo_snapshot()
        expanded_phrase = TemplateEngine.expand_icon(icon_id, fallback_label=label)

        if icon_id.lower() == "emergency" or "emergency" in label.lower():
            self._is_emergency = True

        token = MessageToken(
            token_type=InputType.ICON,
            raw_value=icon_id,
            expanded_text=expanded_phrase,
            timestamp=time.time(),
        )
        self._tokens.append(token)

        # If previous text exists, append sentence
        if not self._current_text:
            self._current_text = expanded_phrase
        else:
            self._current_text = f"{self._current_text.rstrip('. ')}. {expanded_phrase}"

        logger.debug("Added icon [%s] -> '%s'", icon_id, self._current_text)
        return self.get_display_text()

    def add_word(self, word: str) -> str:
        """Add a complete word token with automatic spacing."""
        self._push_undo_snapshot()
        clean_word = word.strip()
        if not clean_word:
            return self.get_display_text()

        token = MessageToken(
            token_type=InputType.WORD,
            raw_value=clean_word,
            expanded_text=clean_word,
            timestamp=time.time(),
        )
        self._tokens.append(token)

        if not self._current_text:
            self._current_text = clean_word
        elif self._current_text.endswith(" "):
            self._current_text += clean_word
        else:
            self._current_text += f" {clean_word}"

        return self.get_display_text()

    def add_character(self, char: str) -> str:
        """Add a single typed character (e.g. from virtual keyboard)."""
        self._push_undo_snapshot()
        if not char:
            return self.get_display_text()

        token = MessageToken(
            token_type=InputType.CHARACTER,
            raw_value=char,
            expanded_text=char,
            timestamp=time.time(),
        )
        self._tokens.append(token)
        self._current_text += char

        return self.get_display_text()

    def add_space(self) -> str:
        """Append a space character."""
        if not self._current_text or self._current_text.endswith(" "):
            return self.get_display_text()

        self._push_undo_snapshot()
        self._current_text += " "
        return self.get_display_text()

    # --- 2. Editing & Deletion Operations ---

    def delete_character(self) -> str:
        """Delete the last single character."""
        if not self._current_text:
            return ""

        self._push_undo_snapshot()
        self._current_text = self._current_text[:-1]

        # Pop trailing token if empty
        if self._tokens:
            last_tok = self._tokens[-1]
            if last_tok.token_type == InputType.CHARACTER:
                self._tokens.pop()

        return self.get_display_text()

    def delete_word(self) -> str:
        """Delete the last whole word or token."""
        if not self._current_text:
            return ""

        self._push_undo_snapshot()
        trimmed = self._current_text.rstrip()

        # Find last space boundary
        last_space_idx = trimmed.rfind(" ")
        if last_space_idx == -1:
            self._current_text = ""
            self._tokens.clear()
        else:
            self._current_text = trimmed[:last_space_idx + 1]
            if self._tokens:
                self._tokens.pop()

        return self.get_display_text()

    def clear(self) -> str:
        """Clear the entire message buffer."""
        if not self._current_text:
            return ""

        self._push_undo_snapshot()
        self._current_text = ""
        self._tokens.clear()
        self._is_confirmed = False
        self._is_cancelled = False
        self._is_emergency = False
        return ""

    def undo(self) -> str:
        """Revert the last modification from the undo history."""
        if not self._undo_stack:
            return self.get_display_text()

        prev_text, prev_tokens = self._undo_stack.pop()
        self._current_text = prev_text
        self._tokens = prev_tokens
        logger.debug("Undo performed. Text reverted to: '%s'", self._current_text)
        return self.get_display_text()

    # --- 3. Confirmation & Lifecycle ---

    def confirm_message(self) -> ComposedMessage:
        """Finalize and confirm the message for Text-to-Speech and caregiver dispatch."""
        self._is_confirmed = True
        self._confirmed_at = time.time()
        logger.info("Message confirmed: '%s'", self.get_spoken_text())
        return self.get_state()

    def cancel_message(self) -> ComposedMessage:
        """Cancel and discard the active message."""
        self._is_cancelled = True
        logger.info("Message cancelled by patient.")
        return self.get_state()

    # --- 4. Getters & Accessors ---

    def get_display_text(self) -> str:
        """Return the raw editable display string."""
        return self._current_text

    def get_spoken_text(self) -> str:
        """Return the polished sentence formatted for Text-to-Speech synthesis."""
        return TemplateEngine.format_sentence(self._current_text)

    def get_state(self) -> ComposedMessage:
        """Emit the complete immutable ComposedMessage record."""
        return ComposedMessage(
            text=self.get_display_text(),
            spoken_text=self.get_spoken_text(),
            tokens=list(self._tokens),
            is_confirmed=self._is_confirmed,
            is_cancelled=self._is_cancelled,
            is_emergency=self._is_emergency,
            created_at=self._created_at,
            confirmed_at=self._confirmed_at,
        )

    def is_empty(self) -> bool:
        """Check if buffer is empty."""
        return len(self._current_text.strip()) == 0
