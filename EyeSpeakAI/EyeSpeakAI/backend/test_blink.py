"""EyeSpeakAI - Step 3 Intentional Blink Detection Live Test Tool.

Demonstrates real-time Eye Aspect Ratio (EAR) computation, temporal smoothing,
and discrimination between involuntary vs intentional blinks.

Usage:
    python test_blink.py [OPTIONS]

Options:
    --camera-index INT     Camera index (default: auto-detected)
    --width INT            Frame width (default: 1280)
    --height INT           Frame height (default: 720)
    --fps INT              Target FPS (default: 30)
    --closed-thresh FLOAT  EAR closure threshold (default: 0.20)
    --open-thresh FLOAT    EAR open threshold (default: 0.25)
    --min-dur FLOAT        Minimum intentional duration in ms (default: 220)
    --max-dur FLOAT        Maximum intentional duration in ms (default: 850)
    --headless             Run without opening GUI window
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
from app.blink import BlinkConfig, BlinkVisualizer, IntentionalBlinkDetector
from app.camera import CameraConfig, CameraManager
from app.vision import VisionPipeline, VisionVisualizer

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("BlinkTest")


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Step 3 Intentional Blink Detection Diagnostic Tool"
    )
    parser.add_argument("--camera-index", type=int, default=None, help="Camera device index")
    parser.add_argument("--width", type=int, default=1280, help="Frame width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Frame height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--closed-thresh", type=float, default=0.20, help="EAR closed threshold (default: 0.20)")
    parser.add_argument("--open-thresh", type=float, default=0.25, help="EAR open threshold (default: 0.25)")
    parser.add_argument("--min-dur", type=float, default=220.0, help="Min intentional duration in ms (default: 220)")
    parser.add_argument("--max-dur", type=float, default=850.0, help="Max intentional duration in ms (default: 850)")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--test-frames", type=int, default=60, help="Frames to test in headless mode")
    return parser.parse_args()


def run_blink_test(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    closed_thresh: float = 0.20,
    open_thresh: float = 0.25,
    min_dur: float = 220.0,
    max_dur: float = 850.0,
    headless: bool = False,
    test_frames: int = 60,
) -> bool:
    """Execute real-time blink detection loop."""
    print("=" * 65)
    print("  EyeSpeakAI - Step 3: Intentional Blink Detection Engine")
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
    vision_vis = VisionVisualizer(
        show_eye_contours=True,
        show_iris=True,
        show_face_box=False,
        show_eye_insets=False,
        show_hud=True,
    )
    vision_pipeline = VisionPipeline(visualizer=vision_vis)

    # 3. Initialize Blink Detector and Visualizer
    blink_config = BlinkConfig(
        ear_closed_threshold=closed_thresh,
        ear_open_threshold=open_thresh,
        min_intentional_duration_ms=min_dur,
        max_intentional_duration_ms=max_dur,
    )
    blink_detector = IntentionalBlinkDetector(config=blink_config)
    blink_visualizer = BlinkVisualizer()

    try:
        logger.info("Opening camera index %d...", camera_index)
        camera.open()
        camera.start()
        logger.info("Camera online (%dx%d at target %d FPS)", camera.actual_width, camera.actual_height, target_fps)
    except Exception as e:
        logger.error("Failed to start camera: %s", e)
        return False

    window_name = "EyeSpeakAI - Step 3: Intentional Blink Detection (Press 'q' to Exit)"
    frames_processed = 0
    start_time = time.perf_counter()

    if not headless:
        print("\n" + "-" * 55)
        print(" [KEYBOARD CONTROLS & INSTRUCTIONS]")
        print("  - Normal Involuntary Blink : Natural quick blink (~100-150ms)")
        print("  - Intentional Blink Action  : Conscious closure (~300-500ms)")
        print("  - Prolonged Closure / Rest  : Eyes closed > 850ms (No trigger)")
        print("  - Press 'q' or 'ESC'        : Graceful Exit")
        print("  - Press 's'                  : Save Screenshot Snapshot")
        print("  - Press 'r'                  : Reset Blink Counters")
        print("-" * 55 + "\n")

    try:
        while True:
            success, raw_frame, metadata = camera.read_frame()

            if not success or raw_frame is None:
                time.sleep(0.005)
                continue

            current_fps = metadata.fps

            # Step A: Run Vision Pipeline (Face & Eye Landmarks)
            vision_result, annotated_frame = vision_pipeline.process_frame(
                raw_frame,
                render_visualization=not headless,
                fps=current_fps,
            )

            # Step B: Run Blink Detector
            blink_state = blink_detector.update(
                vision_result,
                image_width=camera.actual_width,
                image_height=camera.actual_height,
            )

            frames_processed += 1

            if headless:
                if frames_processed % 15 == 0 or frames_processed == 1:
                    logger.info(
                        "Frame #%d | Combined EAR: %.3f | Closed: %s | Intentional Blinks: %d",
                        frames_processed,
                        blink_state.combined_ear,
                        blink_state.is_closed,
                        blink_state.total_intentional_blinks,
                    )
                if frames_processed >= test_frames:
                    logger.info("Headless test completed successfully after %d frames.", test_frames)
                    break
                time.sleep(1.0 / target_fps)
            else:
                # Step C: Render Blink Telemetry HUD
                if annotated_frame is not None:
                    annotated_frame = blink_visualizer.render(annotated_frame, blink_state)
                    cv2.imshow(window_name, annotated_frame)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit key pressed.")
                    break
                elif key in (ord("s"), ord("S")):
                    shot_name = f"blink_cam{camera_index}_{int(time.time())}.jpg"
                    save_img = annotated_frame if annotated_frame is not None else raw_frame
                    cv2.imwrite(shot_name, save_img)
                    logger.info("Saved snapshot: %s", shot_name)
                elif key in (ord("r"), ord("R")):
                    blink_detector.reset()
                    logger.info("Blink counters and state reset.")

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        total_time = time.perf_counter() - start_time
        avg_fps = frames_processed / total_time if total_time > 0 else 0.0

        logger.info("Releasing camera and vision pipeline resources...")
        camera.release()
        vision_pipeline.close()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 65)
        print("  STEP 3 BLINK DETECTION SUMMARY")
        print("=" * 65)
        print(f"  • Total Frames Processed    : {frames_processed}")
        print(f"  • Total Session Duration    : {total_time:.2f} seconds")
        print(f"  • Average Video FPS         : {avg_fps:.1f} FPS")
        print(f"  • Total Intentional Blinks  : {blink_detector._total_intentional}")
        print(f"  • Total Involuntary Blinks  : {blink_detector._total_involuntary}")
        print(f"  • Total Prolonged Closures  : {blink_detector._total_prolonged}")
        print(f"  • Resources Released        : OK")
        print("=" * 65 + "\n")

    return frames_processed > 0


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    devices = CameraManager.list_available_cameras(max_to_probe=6)
    if not devices:
        selected_index = 0 if args.camera_index is None else args.camera_index
    else:
        selected_index = devices[0].index if args.camera_index is None else args.camera_index

    success = run_blink_test(
        camera_index=selected_index,
        width=args.width,
        height=args.height,
        target_fps=args.fps,
        closed_thresh=args.closed_thresh,
        open_thresh=args.open_thresh,
        min_dur=args.min_dur,
        max_dur=args.max_dur,
        headless=args.headless,
        test_frames=args.test_frames,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
