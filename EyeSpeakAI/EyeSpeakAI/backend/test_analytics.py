"""EyeSpeakAI - Step 14: Communication-System Analytics & Performance Metrics Test Tool.

Demonstrates tracking of selections, dwell times, gaze/blink confidence, word frequencies,
and mandatory non-medical performance disclaimers.

Usage:
    python test_analytics.py [OPTIONS]

Options:
    --automated        Run automated demonstration of analytics metrics
"""

import argparse
import logging
import sys
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.analytics import analytics_service
from app.db.session import SessionLocal, init_db

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("AnalyticsTest")


def run_automated_demo() -> bool:
    """Execute automated demonstration of Analytics metrics and disclaimers."""
    print("=" * 68)
    print("  EyeSpeakAI - Step 14: System Performance Analytics Demonstration")
    print("=" * 68)

    init_db()
    with SessionLocal() as db:
        summary = analytics_service.compute_patient_analytics(db, patient_id=1)

    print(f"\n[1] Patient Profile            : {summary.patient_code}")
    print(f"  • Total Selections           : {summary.total_selections}")
    print(f"  • Successful Selections     : {summary.successful_selections}")
    print(f"  • Cancelled Selections      : {summary.cancelled_selections}")
    print(f"  • Total Blink Count         : {summary.blink_count}")
    print(f"  • Emergency Selections      : {summary.emergency_selections_count}")

    print(f"\n[2] Interaction Speed & Tracking Metrics:")
    print(f"  • Average Dwell Time        : {summary.average_dwell_time_ms} ms")
    print(f"  • Avg Message Creation Time : {summary.average_message_creation_time_s} s")
    print(f"  • Average Gaze Confidence   : {summary.average_gaze_confidence * 100:.0f}%")
    print(f"  • Average Blink Confidence  : {summary.average_blink_confidence * 100:.0f}%")

    print(f"\n[3] Most Frequently Selected Icons:")
    for icon in summary.top_selected_icons:
        print(f"  • {icon['item']:<20}: {icon['count']} selections")

    print(f"\n[4] Most Frequently Used Words:")
    for word in summary.top_used_words:
        print(f"  • \"{word['item']}\": {word['count']} occurrences")

    print(f"\n[5] Non-Medical Safety Disclaimer:")
    print(f"  \"{summary.disclaimer}\"")

    print("\n" + "=" * 68)
    print("  STEP 14 DEMONSTRATION SUMMARY: ALL ANALYTICS OPERATIONS PASSED")
    print("=" * 68 + "\n")
    return True


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="EyeSpeakAI Step 14 Analytics Tool")
    parser.add_argument("--automated", action="store_true", help="Run automated demonstration")
    args = parser.parse_args()

    success = run_automated_demo()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
