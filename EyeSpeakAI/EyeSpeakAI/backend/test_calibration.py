"""EyeSpeakAI - Step 4: 9-Point Gaze Calibration System.

Interactive clinical 9-point visual target routine with fixation detection,
outlier rejection, polynomial gaze mapping, and real-time accuracy evaluation.

Usage:
    python test_calibration.py [OPTIONS]

Options:
    --camera-index INT     Camera index (default: auto-detected)
    --width INT            Screen width (default: 1280)
    --height INT           Screen height (default: 720)
    --fps INT              Target FPS (default: 30)
    --patient-id STR       Patient identifier (default: patient_default)
    --headless             Run in automated headless test mode
    --auto-start           Automatically begin calibration without waiting for SPACE key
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
import numpy as np
from app.camera import CameraConfig, CameraManager
from app.gaze import (
    CalibrationConfig,
    CalibrationEngine,
    CalibrationState,
    CalibrationVisualizer,
)
from app.vision import VisionPipeline, VisionVisualizer

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("CalibrationTest")


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="EyeSpeakAI - Step 4: 9-Point Gaze Calibration Tool"
    )
    parser.add_argument("--camera-index", type=int, default=None, help="Camera device index")
    parser.add_argument("--width", type=int, default=1280, help="Screen width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Screen height (default: 720)")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--patient-id", type=str, default="patient_default", help="Patient ID")
    parser.add_argument("--headless", action="store_true", help="Run without opening GUI window")
    parser.add_argument("--auto-start", action="store_true", help="Automatically start calibration")
    return parser.parse_args()


def run_calibration_test(
    camera_index: int,
    width: int = 1280,
    height: int = 720,
    target_fps: int = 30,
    patient_id: str = "patient_default",
    headless: bool = False,
    auto_start: bool = False,
) -> bool:
    """Execute the interactive 9-point calibration routine."""
    print("=" * 65)
    print("  EyeSpeakAI - Step 4: Personalized 9-Point Gaze Calibration")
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

    # 3. Initialize Calibration Engine and Visualizer
    cal_config = CalibrationConfig(
        lead_in_delay_s=0.40,
        target_fixation_duration_s=1.20,
        transition_delay_s=0.30,
    )
    engine = CalibrationEngine(config=cal_config, patient_id=patient_id)
    visualizer = CalibrationVisualizer()

    try:
        logger.info("Opening camera index %d...", camera_index)
        camera.open()
        camera.start()
        logger.info("Camera online (%dx%d at target %d FPS)", camera.actual_width, camera.actual_height, target_fps)
    except Exception as e:
        logger.error("Failed to start camera: %s", e)
        return False

    window_name = "EyeSpeakAI - 9-Point Gaze Calibration (Press 'q' to Exit)"
    frames_processed = 0
    start_time = time.perf_counter()

    if auto_start or headless:
        logger.info("Auto-starting 9-point calibration workflow...")
        engine.start_calibration()

    if not headless:
        print("\n" + "-" * 55)
        print(" [KEYBOARD CONTROLS]")
        print("  - [SPACE] : Start Calibration / Test Live Gaze Tracking")
        print("  - [r]     : Restart Calibration from Point 1")
        print("  - [q]/ESC : Exit Application")
        print("-" * 55 + "\n")

    try:
        while True:
            success, raw_frame, metadata = camera.read_frame()

            if not success or raw_frame is None:
                time.sleep(0.005)
                continue

            current_fps = metadata.fps

            # Step A: Vision Extraction (Face & Eyes)
            vision_result, _ = vision_pipeline.process_frame(
                raw_frame, render_visualization=False, fps=current_fps
            )

            # Step B: Update Calibration State Machine & Gaze Estimation
            state, gaze_result = engine.update(
                vision_result,
                image_width=camera.actual_width,
                image_height=camera.actual_height,
            )

            frames_processed += 1

            if headless:
                if frames_processed % 20 == 0 or frames_processed == 1:
                    target_info = f"Point #{engine.current_target_number} ({engine.current_target.name if engine.current_target else 'None'})" if engine.current_target else "Done"
                    logger.info(
                        "Frame #%d | State: %s | %s | Overall: %.1f%%",
                        frames_processed,
                        state.value,
                        target_info,
                        engine.overall_progress_pct,
                    )
                if state == CalibrationState.COMPLETED or frames_processed >= 600:
                    logger.info("Headless calibration completed. State: %s", state.value)
                    break
                time.sleep(1.0 / target_fps)
            else:
                # Step C: Render Calibration Canvas
                canvas = visualizer.render(
                    engine=engine,
                    gaze_result=gaze_result,
                    screen_width=width,
                    screen_height=height,
                )

                # Add mini camera picture-in-picture preview in the bottom-left
                cam_mini_w, cam_mini_h = 160, 90
                cam_mini = cv2.resize(raw_frame, (cam_mini_w, cam_mini_h), interpolation=cv2.INTER_LINEAR)
                # Border around mini cam
                cv2.rectangle(cam_mini, (0, 0), (cam_mini_w - 1, cam_mini_h - 1), (0, 200, 255), 1)
                canvas[height - cam_mini_h - 20 : height - 20, 20 : 20 + cam_mini_w] = cam_mini

                cv2.imshow(window_name, canvas)

                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' or ESC
                    logger.info("Exit requested.")
                    break
                elif key == ord(" "):  # SPACE
                    if engine.state in (CalibrationState.IDLE, CalibrationState.CANCELLED, CalibrationState.COMPLETED):
                        logger.info("Starting calibration on user SPACE press...")
                        engine.start_calibration()
                elif key in (ord("r"), ord("R")):
                    logger.info("Restarting calibration...")
                    engine.start_calibration()

    except KeyboardInterrupt:
        logger.info("Interrupted by user.")
    finally:
        total_time = time.perf_counter() - start_time

        logger.info("Releasing camera and vision resources...")
        camera.release()
        vision_pipeline.close()

        if not headless:
            cv2.destroyAllWindows()

        print("\n" + "=" * 65)
        print("  STEP 4 CALIBRATION SUMMARY")
        print("=" * 65)
        print(f"  • Total Frames Processed  : {frames_processed}")
        print(f"  • Final Engine State      : {engine.state.value}")
        if engine.active_profile:
            q = engine.active_profile.quality
            print(f"  • Quality Grade           : {q.grade}")
            print(f"  • Root Mean Square Error  : {q.rmse:.4f} (normalized)")
            print(f"  • Mean Error Radius       : {q.mean_error_radius:.4f}")
            print(f"  • Profile ID              : {engine.active_profile.profile_id}")
            print(f"  • Storage Path            : data/calibration/patient_default.json")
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

    success = run_calibration_test(
        camera_index=selected_index,
        width=args.width,
        height=args.height,
        target_fps=args.fps,
        patient_id=args.patient_id,
        headless=args.headless,
        auto_start=args.auto_start,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
