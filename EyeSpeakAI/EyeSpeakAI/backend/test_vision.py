"""EyeSpeakAI - Step 2 Vision & Landmark Extraction Real-Time Test Tool.

Demonstrates real-time face detection, eye contour extraction, and iris tracking
from the live webcam stream.

Usage:
    python test_vision.py [OPTIONS]

Options:
    --camera-index INT     Camera index to use (default: auto-detected or 0)
    --width INT            Desired frame width (default: 1280)
    --height INT           Desired frame height (default: 720)
    --fps INT              Target frame rate (default: 30)
    --headless             Run without opening GUI window (for automated verification)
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
from app.camera import CameraConfig, CameraManager
from app.vision import VisionPipeline, VisionVisualizer

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("VisionTest")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Step 2 Face & Eye Landmark Verification Tool"
    )
    parser.add_argument("--camera-index", type=int, default=None, help="Camera device index")
    parser.add_argument("--width", type=int, default=1280, help="Frame width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Frame height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--headless", action="store_true", help="Run in headless mode without window")
    parser.add_argument("--test-frames", type=int, default=60, help="Frames to test in headless mode")
    return parser.parse_args()


def run_vision_test(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    headless: bool = False,
    test_frames: int = 60,
) -> bool:
    """Execute live vision pipeline test loop."""
    print("=" * 65)
    print("  EyeSpeakAI - Step 2: Real-Time Face & Eye Landmark Engine")
    print("=" * 65)

    # 1. Initialize Camera Manager
    cam_config = CameraConfig(
        camera_index=camera_index,
        width=width,
        height=height,
        target_fps=target_fps,
        buffer_size=1,
    )
    camera = CameraManager(config=cam_config)

    # 2. Initialize Vision Pipeline
    visualizer = VisionVisualizer(
        show_eye_contours=True,
        show_iris=True,
        show_face_box=True,
        show_eye_insets=True,
        show_hud=True,
    )
    pipeline = VisionPipeline(visualizer=visualizer)

    try:
        logger.info("Starting camera hardware index %d...", camera_index)
        camera.open()
        camera.start()
        logger.info("Camera started (%dx%d at target %d FPS)", camera.actual_width, camera.actual_height, target_fps)
    except Exception as e:
        logger.error("Failed to start camera: %s", e)
        return False

    window_name = "EyeSpeakAI - Step 2: Face & Eye Landmarks (Press 'q' to Exit)"
    frames_processed = 0
    faces_detected_count = 0
    total_latency_ms = 0.0
    start_time = time.perf_counter()

    if not headless:
        print("\n" + "-" * 55)
        print(" [KEYBOARD CONTROLS]")
        print("  - Press 'q' or 'ESC' : Graceful Exit")
        print("  - Press 's'           : Save screenshot")
        print("  - Press 'e'           : Toggle Eye Insets (Picture-in-Picture)")
        print("  - Press 'm'           : Toggle Eye Contours")
        print("  - Press 'i'           : Toggle Iris Markers")
        print("-" * 55 + "\n")

    try:
        while True:
            success, raw_frame, metadata = camera.read_frame()

            if not success or raw_frame is None:
                time.sleep(0.005)
                continue

            current_fps = metadata.fps

            # Process frame through vision pipeline
            result, annotated_frame = pipeline.process_frame(
                raw_frame,
                render_visualization=not headless,
                fps=current_fps,
            )

            frames_processed += 1
            total_latency_ms += result.processing_time_ms
            if result.face_detected:
                faces_detected_count += 1

            if headless:
                if frames_processed % 15 == 0 or frames_processed == 1:
                    logger.info(
                        "Frame #%d | Face Detected: %s | Latency: %.1fms | FPS: %.1f",
                        frames_processed,
                        result.face_detected,
                        result.processing_time_ms,
                        current_fps,
                    )
                if frames_processed >= test_frames:
                    logger.info("Headless verification completed successfully after %d frames.", test_frames)
                    break
                time.sleep(1.0 / target_fps)
            else:
                if annotated_frame is not None:
                    cv2.imshow(window_name, annotated_frame)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit requested by user.")
                    break
                elif key in (ord("s"), ord("S")):
                    shot_name = f"landmarks_cam{camera_index}_{int(time.time())}.jpg"
                    save_img = annotated_frame if annotated_frame is not None else raw_frame
                    cv2.imwrite(shot_name, save_img)
                    logger.info("Saved annotated snapshot to: %s", shot_name)
                elif key in (ord("e"), ord("E")):
                    visualizer.show_eye_insets = not visualizer.show_eye_insets
                    logger.info("Eye insets toggled: %s", visualizer.show_eye_insets)
                elif key in (ord("m"), ord("M")):
                    visualizer.show_eye_contours = not visualizer.show_eye_contours
                    logger.info("Eye contours toggled: %s", visualizer.show_eye_contours)
                elif key in (ord("i"), ord("I")):
                    visualizer.show_iris = not visualizer.show_iris
                    logger.info("Iris markers toggled: %s", visualizer.show_iris)

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        total_time = time.perf_counter() - start_time
        avg_fps = frames_processed / total_time if total_time > 0 else 0.0
        avg_latency = total_latency_ms / frames_processed if frames_processed > 0 else 0.0
        det_pct = (faces_detected_count / frames_processed * 100.0) if frames_processed > 0 else 0.0

        logger.info("Releasing camera and vision pipeline resources...")
        camera.release()
        pipeline.close()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 65)
        print("  STEP 2 DIAGNOSTIC SUMMARY")
        print("=" * 65)
        print(f"  • Total Frames Processed  : {frames_processed}")
        print(f"  • Total Session Duration  : {total_time:.2f} seconds")
        print(f"  • Average Video FPS       : {avg_fps:.1f} FPS")
        print(f"  • Average Inference Time  : {avg_latency:.1f} ms / frame")
        print(f"  • Face Tracking Rate      : {det_pct:.1f}% ({faces_detected_count}/{frames_processed} frames)")
        print(f"  • Resource Cleanup        : Cleanly Released")
        print("=" * 65 + "\n")

    return frames_processed > 0


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    # Discover cameras
    devices = CameraManager.list_available_cameras(max_to_probe=6)
    if not devices:
        selected_index = 0 if args.camera_index is None else args.camera_index
    else:
        selected_index = devices[0].index if args.camera_index is None else args.camera_index

    success = run_vision_test(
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
