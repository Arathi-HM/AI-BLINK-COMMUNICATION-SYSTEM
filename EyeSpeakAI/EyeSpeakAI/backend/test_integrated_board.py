"""EyeSpeakAI - Step 7: Fully Integrated End-to-End Assistive Communication System.

Integrates:
- Real-time Webcam Ingestion (CameraManager)
- MediaPipe Face & Eye Landmarks (VisionPipeline)
- Real-Time Intentional Blink Detector (IntentionalBlinkDetector)
- Calibrated 2D Gaze Estimator (GazeEstimator)
- 7-State Communication Selection Machine (SelectionStateMachine)

Usage:
    python test_integrated_board.py [OPTIONS]

Options:
    --camera-index INT     Camera index (default: auto-detect)
    --width INT            Screen width (default: 1280)
    --height INT           Screen height (default: 720)
    --fps INT              Target FPS (default: 30)
    --dwell FLOAT          Dwell time threshold in seconds (default: 1.20)
    --profile STR          Calibration profile path (default: patient_default.json)
    --headless             Run in automated headless test mode
    --test-frames INT      Number of frames to process in headless mode (default: 60)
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

import cv2
from app.blink.schemas import BlinkEvent, BlinkType
from app.board import (
    BoardCategory,
    BoardConfig,
    BoardState,
    IntegratedCommunicationManager,
)
from app.camera import CameraConfig, CameraManager

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("IntegratedBoard")


def parse_arguments() -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Step 7: Integrated Assistive Communication System"
    )
    parser.add_argument("--camera-index", type=int, default=None, help="Camera device index")
    parser.add_argument("--width", type=int, default=1280, help="Screen width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Screen height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--dwell", type=float, default=1.20, help="Dwell time in seconds (default: 1.20)")
    parser.add_argument("--profile", type=str, default="patient_default.json", help="Calibration profile")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--test-frames", type=int, default=60, help="Frames to test in headless mode")
    return parser.parse_args()


def run_integrated_system(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    dwell_time_s: float = 1.20,
    profile_path: str = "patient_default.json",
    headless: bool = False,
    test_frames: int = 60,
) -> bool:
    """Execute the complete end-to-end communication system."""
    print("=" * 68)
    print("  EyeSpeakAI - Step 7: Integrated Assistive Communication System")
    print("=" * 68)

    # 1. Initialize Camera
    cam_config = CameraConfig(
        camera_index=camera_index,
        width=width,
        height=height,
        target_fps=target_fps,
        buffer_size=1,
    )
    camera = CameraManager(config=cam_config)

    # 2. Initialize Integrated Communication Manager
    board_config = BoardConfig(
        dwell_time_s=dwell_time_s,
        screen_width=width,
        screen_height=height,
    )
    manager = IntegratedCommunicationManager(
        board_config=board_config,
        profile_path=profile_path,
        screen_width=width,
        screen_height=height,
    )

    try:
        logger.info("Starting camera hardware index %d...", camera_index)
        camera.open()
        camera.start()
        logger.info("Camera online (%dx%d at target %d FPS)", camera.actual_width, camera.actual_height, target_fps)
    except Exception as e:
        logger.error("Failed to start camera: %s", e)
        return False

    window_name = "EyeSpeakAI - Patient Communication Board (Press 'q' to Exit)"
    frames_processed = 0
    start_time = time.perf_counter()

    if not headless:
        print("\n" + "-" * 55)
        print(" [KEYBOARD CONTROLS]")
        print("  - [1] - [4] : Switch Category (Needs, Health, Speech, Emergency)")
        print("  - [SPACE]   : Simulate Intentional Blink Confirmation")
        print("  - [c]       : Clear Active Message")
        print("  - [r]       : Reset Gaze Kalman Filter")
        print("  - [q]/ESC   : Exit Application")
        print("-" * 55 + "\n")

    try:
        while True:
            success, raw_frame, metadata = camera.read_frame()

            if not success or raw_frame is None:
                time.sleep(0.005)
                continue

            current_fps = metadata.fps

            # Process Complete Pipeline: Vision -> Blink -> Gaze -> State Machine -> Canvas
            telemetry, canvas = manager.process_frame(
                raw_frame=raw_frame,
                fps=current_fps,
            )

            frames_processed += 1

            if headless:
                if frames_processed % 15 == 0 or frames_processed == 1:
                    item_name = telemetry.active_item.label if telemetry.active_item else "None"
                    logger.info(
                        "Frame #%d | State: %s | Item: %s | Dwell: %.1f%% | Gaze: (%.2f, %.2f) | FPS: %.1f",
                        frames_processed,
                        telemetry.state.value.upper(),
                        item_name,
                        telemetry.dwell_progress * 100.0,
                        telemetry.gaze_norm_x,
                        telemetry.gaze_norm_y,
                        current_fps,
                    )
                if frames_processed >= test_frames:
                    logger.info("Headless verification completed successfully after %d frames.", test_frames)
                    break
                time.sleep(1.0 / target_fps)
            else:
                cv2.imshow(window_name, canvas)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit requested.")
                    break
                elif key == ord("1"):
                    manager.set_category(BoardCategory.NEEDS)
                elif key == ord("2"):
                    manager.set_category(BoardCategory.HEALTH)
                elif key == ord("3"):
                    manager.set_category(BoardCategory.COMMUNICATION)
                elif key == ord("4"):
                    manager.set_category(BoardCategory.EMERGENCY)
                elif key in (ord("c"), ord("C")):
                    manager.state_machine.clear_message()
                    logger.info("Message cleared.")
                elif key in (ord("r"), ord("R")):
                    manager.reset_gaze_filter()
                    logger.info("Gaze filter reset.")
                elif key == ord(" "):  # SPACE: Simulated Blink Trigger
                    logger.info("Simulated intentional blink triggered via SPACE key.")
                    fake_blink = BlinkEvent(
                        blink_type=BlinkType.INTENTIONAL,
                        duration_ms=350.0,
                        confidence=0.95,
                        ear_depth=0.12,
                        is_intentional=True,
                        timestamp=time.perf_counter(),
                    )
                    manager.state_machine.update(
                        gaze=manager.gaze_estimator._last_valid_telemetry,
                        blink_event=fake_blink,
                    )

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        total_time = time.perf_counter() - start_time
        avg_fps = frames_processed / total_time if total_time > 0 else 0.0

        logger.info("Releasing camera and vision resources...")
        camera.release()
        manager.close()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 68)
        print("  STEP 7 INTEGRATED SYSTEM SUMMARY")
        print("=" * 68)
        print(f"  • Total Frames Processed  : {frames_processed}")
        print(f"  • Active Category         : {manager.state_machine.active_category.value}")
        print(f"  • Final State             : {manager.state_machine.state.value.upper()}")
        print(f"  • Last Composed Message   : {manager.state_machine.composed_message or 'None'}")
        print(f"  • Total Session Duration  : {total_time:.2f} seconds")
        print(f"  • Average Processing FPS  : {avg_fps:.1f} FPS")
        print(f"  • Resources Released      : Cleanly Released")
        print("=" * 68 + "\n")

    return True


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    devices = CameraManager.list_available_cameras(max_to_probe=6)
    if not devices:
        selected_index = 0 if args.camera_index is None else args.camera_index
    else:
        selected_index = devices[0].index if args.camera_index is None else args.camera_index

    success = run_integrated_system(
        camera_index=selected_index,
        width=args.width,
        height=args.height,
        target_fps=args.fps,
        dwell_time_s=args.dwell,
        profile_path=args.profile,
        headless=args.headless,
        test_frames=args.test_frames,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
