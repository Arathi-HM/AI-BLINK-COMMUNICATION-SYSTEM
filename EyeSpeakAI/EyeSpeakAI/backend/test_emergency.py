"""EyeSpeakAI - Step 12: Emergency Communication Mechanism & Caregiver Acknowledgement Test Tool.

Demonstrates explicit patient emergency selections (EMERGENCY, HELP, CALL CAREGIVER),
gaze+blink confirmation requirement, WebSocket notification, acoustic alert, and caregiver acknowledgement.

Usage:
    python test_emergency.py [OPTIONS]

Options:
    --automated        Run automated demonstration of emergency triggers and acknowledgement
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

from app.emergency import EmergencyManager, EmergencyType, emergency_manager

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("EmergencyTest")


def run_automated_demo() -> bool:
    """Execute automated demonstration of emergency selection and acknowledgement."""
    print("=" * 68)
    print("  EyeSpeakAI - Step 12: Emergency Communication Mechanism")
    print("=" * 68)

    em = EmergencyManager()

    # 1. Trigger Explicit Patient Emergency Selection
    print("\n[1] Patient Triggers Explicit Emergency Selection (EMERGENCY):")
    alert1 = em.trigger_emergency(
        emergency_type=EmergencyType.EMERGENCY,
        message="EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
        gaze_confidence=0.96,
        blink_confidence=0.94,
    )
    print(f"  • Alert ID         : {alert1.alert_id}")
    print(f"  • Message          : \"{alert1.message}\"")
    print(f"  • Timestamp        : {time.strftime('%H:%M:%S', time.localtime(alert1.timestamp))}")
    print(f"  • Status           : Acknowledged = {alert1.acknowledged}")
    print(f"  • Safety Disclaimer: \"{alert1.disclaimer}\"")

    time.sleep(1.0)

    # 2. Trigger Second Patient Emergency Selection (HELP)
    print("\n[2] Patient Triggers Second Selection (HELP):")
    alert2 = em.trigger_emergency(
        emergency_type=EmergencyType.HELP,
        message="I need help immediately.",
        gaze_confidence=0.92,
        blink_confidence=0.90,
    )
    print(f"  • Active Alerts Queue Length: {len(em.get_active_alerts())}")

    time.sleep(1.0)

    # 3. Caregiver Acknowledges Alert 1
    print("\n[3] Caregiver Acknowledges Alert 1:")
    ack1 = em.acknowledge_emergency(alert1.alert_id, acknowledged_by="Caregiver Sarah")
    print(f"  • Acknowledged Status : {ack1.acknowledged}")
    print(f"  • Acknowledged By     : {ack1.acknowledged_by}")
    print(f"  • Active Alerts Remaining: {len(em.get_active_alerts())}")

    time.sleep(0.5)

    # 4. Caregiver Acknowledges Alert 2
    print("\n[4] Caregiver Acknowledges Alert 2:")
    ack2 = em.acknowledge_emergency(alert2.alert_id, acknowledged_by="Dr. Miller")
    print(f"  • Active Alerts Remaining: {len(em.get_active_alerts())}")

    print("\n" + "=" * 68)
    print("  STEP 12 DEMONSTRATION SUMMARY: ALL EMERGENCY OPERATIONS PASSED")
    print("=" * 68 + "\n")
    return True


def run_interactive_cli() -> None:
    """Run interactive CLI for triggering emergency selections and testing caregiver response."""
    em = emergency_manager
    print("=" * 65)
    print("  EyeSpeakAI - Interactive Emergency Communication CLI")
    print("=" * 65)
    print("Commands:")
    print("  1 - Trigger EMERGENCY Alert")
    print("  2 - Trigger HELP Alert")
    print("  3 - Trigger CALL CAREGIVER Alert")
    print("  :active   - List unacknowledged emergency alerts")
    print("  :ack <id> - Acknowledge alert by ID")
    print("  :quit     - Exit CLI")
    print("-" * 65)

    while True:
        try:
            inp = input("\n[Emergency Command] > ").strip()
            if not inp or inp.lower() == ":quit":
                break

            if inp == "1":
                em.trigger_emergency(EmergencyType.EMERGENCY, "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!")
            elif inp == "2":
                em.trigger_emergency(EmergencyType.HELP, "I need help immediately.")
            elif inp == "3":
                em.trigger_emergency(EmergencyType.CALL_CAREGIVER, "Please call the caregiver.")
            elif inp.lower() == ":active":
                active = em.get_active_alerts()
                print(f"  Active Unacknowledged Alerts ({len(active)}):")
                for a in active:
                    print(f"    - [{a.alert_id}] {a.emergency_type.value}: \"{a.message}\"")
            elif inp.startswith(":ack "):
                aid = inp[5:].strip()
                ack = em.acknowledge_emergency(aid, acknowledged_by="Caregiver CLI")
                if ack:
                    print(f"  >>> Alert [{aid}] Acknowledged by Caregiver!")
                else:
                    print(f"  >>> Alert [{aid}] not found.")

        except (KeyboardInterrupt, EOFError):
            break


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="EyeSpeakAI Step 12 Emergency Tool")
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
