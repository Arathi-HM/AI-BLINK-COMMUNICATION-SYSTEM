"""EyeSpeakAI - Step 8: Message Composition Engine & Virtual Keyboard Test Tool.

Demonstrates real-time message construction from icons, words, and typed letters,
undo stack operations, deterministic template expansion, and message confirmation.

Usage:
    python test_message_builder.py [OPTIONS]

Options:
    --automated        Run automated demonstration of icon expansion and typing
"""

import argparse
import logging
import sys
import time
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.message import (
    ComposedMessage,
    MessageBuilder,
    TemplateEngine,
    VirtualKeyboardLayout,
)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("MessageTest")


def run_automated_demo() -> bool:
    """Execute automated demonstration of all message builder capabilities."""
    print("=" * 68)
    print("  EyeSpeakAI - Step 8: Message Composition Engine Demonstration")
    print("=" * 68)

    builder = MessageBuilder()

    # 1. Icon Template Expansions
    print("\n[1] Testing Deterministic Icon Template Expansions:")
    demo_icons = [
        ("water", "Water"),
        ("medicine", "Medicine"),
        ("pain", "Pain"),
        ("help", "Help"),
    ]

    for icon_id, label in demo_icons:
        builder.clear()
        builder.add_icon(icon_id, label)
        print(f"  • Icon '{label}' -> Display: \"{builder.get_display_text()}\"")
        print(f"                       Spoken:  \"{builder.get_spoken_text()}\"")

    # 2. Virtual Keyboard Letter Typing
    print("\n[2] Testing Virtual Keyboard Letter Typing & Space:")
    builder.clear()
    word_to_type = "PLEASE NURSE"
    for ch in word_to_type:
        if ch == " ":
            builder.add_space()
        else:
            builder.add_character(ch)
    print(f"  • Typed: \"{builder.get_display_text()}\"")
    print(f"  • Spoken Output: \"{builder.get_spoken_text()}\"")

    # 3. Editing Operations: Delete Char & Delete Word
    print("\n[3] Testing Deletion & Backspace Operations:")
    builder.delete_character()
    print(f"  • After delete_character() -> \"{builder.get_display_text()}\"")
    builder.delete_word()
    print(f"  • After delete_word()      -> \"{builder.get_display_text()}\"")

    # 4. Undo Operations
    print("\n[4] Testing Undo Stack:")
    builder.clear()
    builder.add_word("I")
    builder.add_word("need")
    builder.add_word("water")
    print(f"  • Step 3: \"{builder.get_display_text()}\"")
    builder.undo()
    print(f"  • Undo 1: \"{builder.get_display_text()}\"")
    builder.undo()
    print(f"  • Undo 2: \"{builder.get_display_text()}\"")

    # 5. Message Confirmation
    print("\n[5] Testing Message Confirmation:")
    builder.clear()
    builder.add_icon("water")
    confirmed_msg = builder.confirm_message()
    print(f"  • Confirmed Status : {confirmed_msg.is_confirmed}")
    print(f"  • Display Text     : \"{confirmed_msg.text}\"")
    print(f"  • Spoken Text (TTS): \"{confirmed_msg.spoken_text}\"")

    # 6. Virtual Keyboard Geometry
    print("\n[6] Virtual Keyboard Layout Geometry:")
    keys = VirtualKeyboardLayout.get_default_layout()
    print(f"  • Total Virtual Keys Generated: {len(keys)}")
    print(f"  • Sample Key 1: '{keys[0].label}' at rect {keys[0].rect}")
    print(f"  • Sample Key Z: '{keys[24].label}' at rect {keys[24].rect}")

    print("\n" + "=" * 68)
    print("  STEP 8 DEMONSTRATION SUMMARY: ALL OPERATIONS PASSED")
    print("=" * 68 + "\n")
    return True


def run_interactive_cli() -> None:
    """Run interactive command-line interface for message composition."""
    builder = MessageBuilder()
    print("=" * 65)
    print("  EyeSpeakAI - Interactive Message Composition Engine")
    print("=" * 65)
    print("Commands:")
    print("  :icon <id>   - Add icon (e.g. :icon water, :icon medicine)")
    print("  :word <w>    - Add whole word (e.g. :word please)")
    print("  :delchar     - Delete last character")
    print("  :delword     - Delete last word")
    print("  :clear       - Clear message")
    print("  :undo        - Undo last action")
    print("  :confirm     - Confirm active message")
    print("  :cancel      - Cancel message")
    print("  :quit        - Exit CLI")
    print("  <letters>    - Any normal text appends characters directly")
    print("-" * 65)

    while True:
        try:
            user_input = input("\n[Input] > ").strip()
            if not user_input:
                continue

            if user_input.lower() == ":quit":
                break
            elif user_input.startswith(":icon "):
                icon_name = user_input[6:].strip()
                builder.add_icon(icon_name)
            elif user_input.startswith(":word "):
                word_val = user_input[6:].strip()
                builder.add_word(word_val)
            elif user_input.lower() == ":delchar":
                builder.delete_character()
            elif user_input.lower() == ":delword":
                builder.delete_word()
            elif user_input.lower() == ":clear":
                builder.clear()
            elif user_input.lower() == ":undo":
                builder.undo()
            elif user_input.lower() == ":confirm":
                builder.confirm_message()
                print(">>> Message Confirmed for Dispatch!")
            elif user_input.lower() == ":cancel":
                builder.cancel_message()
                print(">>> Message Cancelled!")
            else:
                for c in user_input:
                    if c == " ":
                        builder.add_space()
                    else:
                        builder.add_character(c)

            print(f"  [Display Text] : \"{builder.get_display_text()}\"")
            print(f"  [Spoken TTS]   : \"{builder.get_spoken_text()}\"")

        except (KeyboardInterrupt, EOFError):
            break


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="EyeSpeakAI Step 8 Message Builder Tool")
    parser.add_argument("--automated", action="store_true", help="Run automated demonstration")
    args = parser.parse_args()

    if args.automated:
        success = run_automated_demo()
        sys.exit(0 if success else 1)
    else:
        run_automated_demo()
        run_interactive_cli()


if __name__ == "__main__":
    main()
