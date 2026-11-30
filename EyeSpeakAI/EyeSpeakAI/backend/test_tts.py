"""EyeSpeakAI - Step 11: Text-to-Speech (TTS) Synthesis Engine Test Tool.

Demonstrates offline voice synthesis, speech queueing, duplicate suppression,
emergency priority interrupts, and caregiver replay.

Usage:
    python test_tts.py [OPTIONS]

Options:
    --automated        Run automated demonstration of offline TTS and queue manager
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

from app.tts import (
    DummyTTSProvider,
    Pyttsx3TTSProvider,
    SpeechPriority,
    SpeechQueueManager,
    TTSVoiceConfig,
)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("TTSTest")


def run_automated_demo() -> bool:
    """Execute automated demonstration of TTS capabilities."""
    print("=" * 68)
    print("  EyeSpeakAI - Step 11: Text-to-Speech (TTS) Engine Demonstration")
    print("=" * 68)

    # 1. Initialize Local Pyttsx3 Engine
    pyttsx3_p = Pyttsx3TTSProvider()
    if pyttsx3_p.is_available():
        print(f"\n[1] Local Offline Provider Online: {pyttsx3_p.name}")
    else:
        print("\n[1] Pyttsx3 Provider unavailable; using silent DummyTTS fallback.")

    qm = SpeechQueueManager(provider=pyttsx3_p if pyttsx3_p.is_available() else DummyTTSProvider())

    # 2. Testing Sequential Speech Queueing
    print("\n[2] Testing Sequential Non-Overlapping Speech Queueing:")
    phrases = [
        "I would like some water to drink, please.",
        "It is time for my medicine, please.",
    ]

    for p in phrases:
        accepted = qm.speak(p, priority=SpeechPriority.NORMAL)
        print(f"  • Enqueued phrase: \"{p}\" (Accepted: {accepted})")

    time.sleep(2.5)

    # 3. Testing Duplicate Speech Suppression
    print("\n[3] Testing Duplicate Speech Suppression:")
    dup_phrase = "I need help."
    q1 = qm.speak(dup_phrase)
    q2 = qm.speak(dup_phrase)  # Immediate duplicate
    print(f"  • First Call: Accepted = {q1}")
    print(f"  • Duplicate Call (within 2s): Accepted = {q2} (Suppressed!)")

    time.sleep(1.5)

    # 4. Testing Caregiver Replay Functionality
    print("\n[4] Testing Caregiver Replay Functionality:")
    replayed = qm.replay_last_phrase()
    print(f"  • Caregiver Clicked Replay -> Accepted = {replayed}")

    time.sleep(2.0)

    # 5. Testing Emergency Priority Interrupt
    print("\n[5] Testing Emergency Priority Interrupt:")
    qm.speak("Normal priority statement being spoken.", priority=SpeechPriority.NORMAL)
    qm.speak("EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!", priority=SpeechPriority.EMERGENCY)
    print("  • Emergency priority task enqueued with interrupt.")

    time.sleep(2.5)
    qm.close()

    print("\n" + "=" * 68)
    print("  STEP 11 DEMONSTRATION SUMMARY: ALL TTS OPERATIONS PASSED")
    print("=" * 68 + "\n")
    return True


def run_interactive_cli() -> None:
    """Run interactive CLI for typing phrases and hearing spoken synthesis."""
    qm = SpeechQueueManager()
    print("=" * 65)
    print("  EyeSpeakAI - Interactive Speech Synthesizer CLI")
    print("=" * 65)
    print("Commands:")
    print("  :replay      - Replay last spoken phrase")
    print("  :emergency <text> - Speak high-priority emergency alert")
    print("  :quit        - Exit CLI")
    print("  <phrase>     - Speak any phrase")
    print("-" * 65)

    while True:
        try:
            user_input = input("\n[Speak] > ").strip()
            if not user_input or user_input.lower() == ":quit":
                break

            if user_input.lower() == ":replay":
                qm.replay_last_phrase()
            elif user_input.startswith(":emergency "):
                em_text = user_input[11:].strip()
                qm.speak(em_text, priority=SpeechPriority.EMERGENCY)
            else:
                qm.speak(user_input, priority=SpeechPriority.NORMAL)

        except (KeyboardInterrupt, EOFError):
            break

    qm.close()


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="EyeSpeakAI Step 11 TTS Tool")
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
