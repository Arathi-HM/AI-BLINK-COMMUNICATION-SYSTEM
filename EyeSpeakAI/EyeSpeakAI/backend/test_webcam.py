"""EyeSpeakAI - Standalone Real-Time Webcam Test Script.

Proves the webcam capture system works reliably with live video display,
hardware scanning, FPS monitoring, and graceful exit handling.

Usage:
    python test_webcam.py [OPTIONS]

Options:
    --camera-index INT     Camera index to use (default: auto-detected or 0)
    --width INT            Desired capture width (default: 1280)
    --height INT           Desired capture height (default: 720)
    --fps INT              Desired target FPS (default: 30)
    --headless             Run without opening GUI window (for automated testing / CI)
    --test-frames INT      Number of frames to capture in headless mode (default: 60)
"""

import argparse
import logging
import sys
import time
from pathlib import Path

# Add backend directory to sys.path to allow running directly
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import cv2
from app.camera import (
    CameraBusyError,
    CameraConfig,
    CameraError,
    CameraManager,
    CameraNotFoundError,
    CameraPermissionError,
)

# Configure rich logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("WebcamTest")


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Real-Time Webcam Diagnostic & Verification Tool"
    )
    parser.add_argument(
        "--camera-index",
        type=int,
        default=None,
        help="Camera device index (default: auto-detect first available)",
    )
    parser.add_argument(
        "--width",
        type=int,
        default=1280,
        help="Frame width (default: 1280)",
    )
    parser.add_argument(
        "--height",
        type=int,
        default=720,
        help="Frame height (default: 720)",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=30,
        help="Target frame rate (default: 30)",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run without displaying GUI window (useful for automated testing)",
    )
    parser.add_argument(
        "--test-frames",
        type=int,
        default=60,
        help="Maximum frames to capture in headless test mode (default: 60)",
    )
    return parser.parse_args()


def run_webcam_test(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    headless: bool = False,
    test_frames: int = 60,
) -> bool:
    """Execute the live webcam capture and display loop."""
    print("=" * 65)
    print("  EyeSpeakAI - Real-Time Webcam Verification Engine")
    print("=" * 65)

    config = CameraConfig(
        camera_index=camera_index,
        width=width,
        height=height,
        target_fps=target_fps,
        buffer_size=1,
    )

    manager = CameraManager(config=config)

    try:
        logger.info("Initializing camera device index %d...", camera_index)
        manager.open()
        manager.start()
        logger.info(
            "Hardware initialized: %dx%d (Target: %d FPS)",
            manager.actual_width,
            manager.actual_height,
            target_fps,
        )
    except CameraNotFoundError as e:
        logger.error("Camera Not Found: %s", e)
        print("\n[ERROR] Camera device not found!")
        print("-> Please check that your webcam is plugged in.")
        return False
    except CameraPermissionError as e:
        logger.error("Permission Denied: %s", e)
        print("\n[ERROR] Camera access denied by OS permissions!")
        print("-> Check: Windows Settings > Privacy & Security > Camera > Allow apps to access your camera.")
        return False
    except CameraBusyError as e:
        logger.error("Camera Busy: %s", e)
        print("\n[ERROR] Camera is currently locked or in use by another application!")
        print("-> Please close Zoom, Teams, Skype, or other camera applications and try again.")
        return False
    except CameraError as e:
        logger.error("Camera Error: %s", e)
        return False

    window_name = "EyeSpeakAI - Live Webcam Test (Press 'q' or ESC to Exit)"
    frames_processed = 0
    start_time = time.perf_counter()

    if not headless:
        print("\n" + "-" * 50)
        print(" [KEYBOARD CONTROLS]")
        print("  - Press 'q' or 'ESC' : Graceful Exit")
        print("  - Press 's'           : Save frame screenshot")
        print("-" * 50 + "\n")

    try:
        while True:
            success, frame, metadata = manager.read_frame()

            if not success or frame is None:
                time.sleep(0.01)
                continue

            frames_processed += 1
            current_fps = metadata.fps

            if headless:
                if frames_processed % 15 == 0 or frames_processed == 1:
                    logger.info(
                        "Captured frame #%d | Resolution: %dx%d | Measured FPS: %.1f",
                        frames_processed,
                        metadata.width,
                        metadata.height,
                        current_fps,
                    )
                if frames_processed >= test_frames:
                    logger.info("Headless test completed successfully after %d frames.", test_frames)
                    break
                time.sleep(1.0 / target_fps)
            else:
                # Add telemetry HUD overlay
                annotated_frame = manager.draw_telemetry_overlay(
                    frame=frame,
                    fps=current_fps,
                    extra_status="Press 'q' to Quit | 's' to Save Snapshot",
                )

                # Show live video
                cv2.imshow(window_name, annotated_frame)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit key pressed by user.")
                    break
                elif key in (ord("s"), ord("S")):
                    screenshot_name = f"snapshot_cam{camera_index}_{int(time.time())}.jpg"
                    cv2.imwrite(screenshot_name, frame)
                    logger.info("Saved snapshot: %s", screenshot_name)

    except KeyboardInterrupt:
        logger.info("Interrupted by user (Ctrl+C).")
    finally:
        total_time = time.perf_counter() - start_time
        avg_fps = frames_processed / total_time if total_time > 0 else 0.0

        logger.info("Cleaning up and releasing camera resources...")
        manager.release()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 65)
        print("  TEST SUMMARY")
        print("=" * 65)
        print(f"  • Total Frames Processed : {frames_processed}")
        print(f"  • Total Session Duration : {total_time:.2f} seconds")
        print(f"  • Average Session FPS    : {avg_fps:.1f} FPS")
        print(f"  • Camera Status          : Safely Released")
        print("=" * 65 + "\n")

    return frames_processed > 0


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    # Step 1: Scan for cameras
    print("\nScanning for connected camera hardware...")
    devices = CameraManager.list_available_cameras(max_to_probe=6)

    if not devices:
        print("\n[WARNING] No camera devices responded to scanning.")
        if args.camera_index is None:
            print("Defaulting to index 0. If a webcam is connected, we will attempt to open it directly.")
            selected_index = 0
        else:
            selected_index = args.camera_index
    else:
        print(f"\nFound {len(devices)} available camera device(s):")
        for dev in devices:
            res_str = f"{dev.default_resolution[0]}x{dev.default_resolution[1]}" if dev.default_resolution else "Unknown"
            print(f"  [{dev.index}] {dev.name} (Backend: {dev.backend_name}, Res: {res_str})")

        if args.camera_index is not None:
            selected_index = args.camera_index
        else:
            selected_index = devices[0].index
            print(f"\nAuto-selecting primary camera at index [{selected_index}].")

    # Step 2: Run verification loop
    success = run_webcam_test(
        camera_index=selected_index,
        width=args.width,
        height=args.height,
        target_fps=args.fps,
        headless=args.headless,
        test_frames=args.test_frames,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
