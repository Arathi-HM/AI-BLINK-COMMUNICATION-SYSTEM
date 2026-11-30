"""EyeSpeakAI - Step 5: Real-Time Gaze Estimation & Smooth Cursor Tracking.

Estimates normalized and pixel-space screen gaze coordinates from webcam landmarks
using personalized calibration, Kalman temporal smoothing, and fixation stability analysis.

Usage:
    python test_gaze.py [OPTIONS]

Options:
    --camera-index INT     Camera index (default: auto-detect)
    --width INT            Screen width (default: 1280)
    --height INT           Screen height (default: 720)
    --fps INT              Target FPS (default: 30)
    --profile STR          Calibration profile path (default: patient_default.json)
    --headless             Run in automated headless test mode
    --test-frames INT      Number of frames to process in headless mode (default: 60)
"""

import argparse
import logging
import math
import sys
import time
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import cv2
import numpy as np
from app.camera import CameraConfig, CameraManager
from app.gaze import FixationState, GazeEstimator, GazeTelemetry
from app.vision import VisionPipeline, VisionVisualizer

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("GazeTest")


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Step 5: Real-Time Gaze Estimation Engine"
    )
    parser.add_argument("--camera-index", type=int, default=None, help="Camera device index")
    parser.add_argument("--width", type=int, default=1280, help="Screen width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Screen height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--profile", type=str, default="patient_default.json", help="Calibration profile")
    parser.add_argument("--headless", action="store_true", help="Run without GUI window")
    parser.add_argument("--test-frames", type=int, default=60, help="Frames to test in headless mode")
    return parser.parse_args()


def draw_gaze_cursor_and_telemetry(
    canvas: np.ndarray,
    telemetry: GazeTelemetry,
    fps: float,
    screen_width: int,
    screen_height: int,
) -> np.ndarray:
    """Render smooth assistive gaze cursor and telemetry overlay onto the screen canvas."""
    annotated = canvas.copy()
    h, w = screen_height, screen_width

    # 1. Draw 3x3 Section Grid Lines
    for x_rat in (1 / 3, 2 / 3):
        x = int(w * x_rat)
        cv2.line(annotated, (x, 0), (x, h), (40, 45, 55), 1, cv2.LINE_AA)
    for y_rat in (1 / 3, 2 / 3):
        y = int(h * y_rat)
        cv2.line(annotated, (0, y), (w, y), (40, 45, 55), 1, cv2.LINE_AA)

    # 2. Draw Smooth Gaze Cursor if Valid
    if telemetry.is_valid:
        gx, gy = telemetry.screen_x, telemetry.screen_y

        # Determine cursor color by fixation stability
        if telemetry.fixation_state == FixationState.FIXATED:
            cursor_color = (0, 255, 0)      # Bright Green (Fixated)
            outer_ring_color = (0, 200, 100)
        elif telemetry.fixation_state == FixationState.TRANSITING:
            cursor_color = (255, 180, 0)    # Cyan / Sky Blue (Moving / Saccade)
            outer_ring_color = (200, 150, 0)
        else:
            cursor_color = (0, 165, 255)    # Amber (Unstable)
            outer_ring_color = (0, 120, 200)

        # Outer smooth aura
        pulse = 0.5 + 0.5 * math.sin(time.perf_counter() * 8.0)
        ring_r = int(22 + 4 * pulse)
        cv2.circle(annotated, (gx, gy), ring_r, outer_ring_color, 2, cv2.LINE_AA)

        # Crosshair lines
        cv2.line(annotated, (gx - 30, gy), (gx + 30, gy), cursor_color, 1, cv2.LINE_AA)
        cv2.line(annotated, (gx, gy - 30), (gx, gy + 30), cursor_color, 1, cv2.LINE_AA)

        # Solid inner bullseye
        cv2.circle(annotated, (gx, gy), 5, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(annotated, (gx, gy), 3, (0, 0, 255), -1, cv2.LINE_AA)

        # Coordinate tooltip near cursor
        cv2.putText(
            annotated,
            f"({telemetry.norm_x:.2f}, {telemetry.norm_y:.2f})",
            (gx + 18, gy - 12),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    # 3. Telemetry HUD (Top-Left Box)
    hud_w, hud_h = 390, 145
    cv2.rectangle(annotated, (15, 15), (15 + hud_w, 15 + hud_h), (20, 25, 35), -1)
    cv2.rectangle(annotated, (15, 15), (15 + hud_w, 15 + hud_h), (0, 200, 255), 1)

    cv2.putText(annotated, "EyeSpeakAI - Gaze Telemetry Engine", (28, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 220, 255), 1, cv2.LINE_AA)

    # Normalized and Screen Pixel Coordinates
    cv2.putText(
        annotated,
        f"Gaze Normalized : X={telemetry.norm_x:.3f}, Y={telemetry.norm_y:.3f}",
        (28, 66),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.46,
        (230, 230, 230),
        1,
        cv2.LINE_AA,
    )
    cv2.putText(
        annotated,
        f"Screen Pixels   : ({telemetry.screen_x} px, {telemetry.screen_y} px)",
        (28, 88),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.46,
        (200, 200, 200),
        1,
        cv2.LINE_AA,
    )

    # Fixation Stability & Confidence
    state_str = telemetry.fixation_state.value.upper()
    state_col = (0, 255, 0) if telemetry.fixation_state == FixationState.FIXATED else ((255, 180, 0) if telemetry.fixation_state == FixationState.TRANSITING else (0, 0, 255))
    cv2.putText(
        annotated,
        f"Fixation State  : {state_str} ({int(telemetry.fixation_stability * 100)}%)",
        (28, 112),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.46,
        state_col,
        1,
        cv2.LINE_AA,
    )

    conf_pct = int(telemetry.confidence * 100)
    cv2.putText(
        annotated,
        f"Confidence: {conf_pct}%  |  FPS: {fps:.1f}",
        (28, 136),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.46,
        (0, 220, 255),
        1,
        cv2.LINE_AA,
    )

    # Non-Clinical Prototype Notice (Bottom-Right)
    cv2.putText(
        annotated,
        "Prototype Interface - Not A Clinical Diagnostic Device",
        (w - 440, h - 15),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.42,
        (120, 120, 130),
        1,
        cv2.LINE_AA,
    )

    return annotated


def run_gaze_test(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    profile_path: str = "patient_default.json",
    headless: bool = False,
    test_frames: int = 60,
) -> bool:
    """Execute the live real-time gaze estimation test."""
    print("=" * 65)
    print("  EyeSpeakAI - Step 5: Real-Time Gaze Position Estimation")
    print("=" * 65)

    # 1. Initialize Camera
    cam_config = CameraConfig(
        camera_index=camera_index,
        width=width,
        height=height,
        target_fps=target_fps,
        buffer_size=1,
    )
    camera = CameraManager(config=cam_config)

    # 2. Initialize Vision Pipeline
    vision_pipeline = VisionPipeline(visualizer=VisionVisualizer(show_eye_insets=False, show_hud=False))

    # 3. Initialize Gaze Estimator
    estimator = GazeEstimator(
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

    window_name = "EyeSpeakAI - Step 5: Live Gaze Tracking (Press 'q' to Exit)"
    frames_processed = 0
    valid_gaze_frames = 0
    start_time = time.perf_counter()

    if not headless:
        print("\n" + "-" * 55)
        print(" [KEYBOARD CONTROLS]")
        print("  - 'q' or 'ESC' : Exit Application")
        print("  - 's'           : Save Screenshot Snapshot")
        print("  - 'r'           : Reset Kalman Smoothing Filter")
        print("-" * 55 + "\n")

    try:
        while True:
            success, raw_frame, metadata = camera.read_frame()

            if not success or raw_frame is None:
                time.sleep(0.005)
                continue

            current_fps = metadata.fps

            # Step A: Landmark Detection
            vision_result, _ = vision_pipeline.process_frame(
                raw_frame, render_visualization=False, fps=current_fps
            )

            # Step B: Real-Time Gaze Estimation
            telemetry = estimator.estimate(
                vision_result=vision_result,
                screen_width=width,
                screen_height=height,
            )

            frames_processed += 1
            if telemetry.is_valid:
                valid_gaze_frames += 1

            if headless:
                if frames_processed % 15 == 0 or frames_processed == 1:
                    logger.info(
                        "Frame #%d | Norm: (%.3f, %.3f) | Pixel: (%d, %d) | State: %s | Conf: %.2f | FPS: %.1f",
                        frames_processed,
                        telemetry.norm_x,
                        telemetry.norm_y,
                        telemetry.screen_x,
                        telemetry.screen_y,
                        telemetry.fixation_state.value,
                        telemetry.confidence,
                        current_fps,
                    )
                if frames_processed >= test_frames:
                    logger.info("Headless verification completed successfully after %d frames.", test_frames)
                    break
                time.sleep(1.0 / target_fps)
            else:
                # Step C: Render Dark High-Contrast Canvas with Gaze Cursor
                canvas = np.full((height, width, 3), (15, 18, 25), dtype=np.uint8)

                # Add mini camera picture-in-picture preview in the bottom-left
                cam_mini_w, cam_mini_h = 160, 90
                cam_mini = cv2.resize(raw_frame, (cam_mini_w, cam_mini_h), interpolation=cv2.INTER_LINEAR)
                cv2.rectangle(cam_mini, (0, 0), (cam_mini_w - 1, cam_mini_h - 1), (0, 200, 255), 1)
                canvas[height - cam_mini_h - 20 : height - 20, 20 : 20 + cam_mini_w] = cam_mini

                annotated_canvas = draw_gaze_cursor_and_telemetry(
                    canvas=canvas,
                    telemetry=telemetry,
                    fps=current_fps,
                    screen_width=width,
                    screen_height=height,
                )

                cv2.imshow(window_name, annotated_canvas)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit requested.")
                    break
                elif key in (ord("s"), ord("S")):
                    shot_name = f"gaze_cam{camera_index}_{int(time.time())}.jpg"
                    cv2.imwrite(shot_name, annotated_canvas)
                    logger.info("Saved snapshot to: %s", shot_name)
                elif key in (ord("r"), ord("R")):
                    estimator.reset_filter()
                    logger.info("Kalman filter reset.")

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        total_time = time.perf_counter() - start_time
        avg_fps = frames_processed / total_time if total_time > 0 else 0.0
        track_rate = (valid_gaze_frames / frames_processed * 100.0) if frames_processed > 0 else 0.0

        logger.info("Releasing camera and vision resources...")
        camera.release()
        vision_pipeline.close()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 65)
        print("  STEP 5 GAZE ESTIMATION SUMMARY")
        print("=" * 65)
        print(f"  • Total Frames Processed  : {frames_processed}")
        print(f"  • Valid Gaze Frames       : {valid_gaze_frames} ({track_rate:.1f}%)")
        print(f"  • Total Session Duration  : {total_time:.2f} seconds")
        print(f"  • Average Video FPS       : {avg_fps:.1f} FPS")
        print(f"  • Resources Released      : Cleanly Released")
        print("=" * 65 + "\n")

    return True


def main():
    """Main CLI entry point."""
    args = parse_arguments()

    devices = CameraManager.list_available_cameras(max_to_probe=6)
    if not devices:
        selected_index = 0 if args.camera_index is None else args.camera_index
    else:
        selected_index = devices[0].index if args.camera_index is None else args.camera_index

    success = run_gaze_test(
        camera_index=selected_index,
        width=args.width,
        height=args.height,
        target_fps=args.fps,
        profile_path=args.profile,
        headless=args.headless,
        test_frames=args.test_frames,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
