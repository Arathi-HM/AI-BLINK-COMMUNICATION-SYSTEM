"""Unit tests for the Vision subsystem (Face Landmarker, Eye Extractor, Visualizer, Pipeline)."""

import pytest
import numpy as np

from app.vision.schemas import LandmarkPoint, FaceLandmarksResult, EyeLandmarks, IrisLandmarks
from app.vision.eye_extractor import EyeLandmarkExtractor, EyeLandmarkIndices
from app.vision.visualizer import VisionVisualizer
from app.vision.pipeline import VisionPipeline
from app.vision.detector import FaceLandmarkDetector


def test_landmark_point_to_pixel():
    """Verify coordinate transformation from normalized [0, 1] to pixel space."""
    lm = LandmarkPoint(x=0.5, y=0.25)
    px_x, px_y = lm.to_pixel(image_width=1280, image_height=720)
    assert px_x == 640
    assert px_y == 180

    # Test edge clamping
    lm_out_of_bounds = LandmarkPoint(x=-0.2, y=1.5)
    clamped_x, clamped_y = lm_out_of_bounds.to_pixel(image_width=100, image_height=100)
    assert clamped_x == 0
    assert clamped_y == 99


def test_eye_landmark_extractor_with_mock_landmarks():
    """Verify eye and iris extraction with a full set of 478 mock landmarks."""
    # Create 478 mock landmarks positioned across the face
    mock_landmarks = [
        LandmarkPoint(x=0.3 + (i * 0.0005), y=0.3 + (i * 0.0005), z=0.0)
        for i in range(478)
    ]

    # Explicitly position left iris center (468) and right iris center (473)
    mock_landmarks[468] = LandmarkPoint(x=0.35, y=0.35)
    mock_landmarks[473] = LandmarkPoint(x=0.65, y=0.35)

    extractor = EyeLandmarkExtractor()

    # Left eye
    left_eye = extractor.extract_left_eye(mock_landmarks, 640, 480)
    assert left_eye is not None
    assert len(left_eye.contour_landmarks) == len(EyeLandmarkIndices.LEFT_EYE_CONTOUR)
    assert len(left_eye.key_ear_landmarks) == len(EyeLandmarkIndices.LEFT_EYE_EAR_POINTS)
    assert left_eye.bounding_box_px[2] > left_eye.bounding_box_px[0]

    # Right eye
    right_eye = extractor.extract_right_eye(mock_landmarks, 640, 480)
    assert right_eye is not None
    assert len(right_eye.contour_landmarks) == len(EyeLandmarkIndices.RIGHT_EYE_CONTOUR)
    assert len(right_eye.key_ear_landmarks) == len(EyeLandmarkIndices.RIGHT_EYE_EAR_POINTS)

    # Left iris
    left_iris = extractor.extract_left_iris(mock_landmarks, 640, 480)
    assert left_iris is not None
    assert left_iris.center_px == (int(0.35 * 640), int(0.35 * 480))
    assert left_iris.radius_px >= 2.0

    # Right iris
    right_iris = extractor.extract_right_iris(mock_landmarks, 640, 480)
    assert right_iris is not None
    assert right_iris.center_px == (int(0.65 * 640), int(0.35 * 480))


def test_eye_extractor_insufficient_landmarks():
    """Verify that extractor returns None safely when given empty or truncated landmarks."""
    extractor = EyeLandmarkExtractor()
    assert extractor.extract_left_eye([], 640, 480) is None
    assert extractor.extract_right_eye([LandmarkPoint(0.1, 0.1)] * 50, 640, 480) is None
    assert extractor.extract_left_iris([LandmarkPoint(0.1, 0.1)] * 400, 640, 480) is None


def test_vision_visualizer_rendering():
    """Verify visualizer renders annotations onto synthetic frame without error."""
    visualizer = VisionVisualizer()
    frame = np.zeros((480, 640, 3), dtype=np.uint8)

    # 1. Render on frame with no face detected
    empty_result = FaceLandmarksResult(face_detected=False)
    annotated = visualizer.render(frame, empty_result, fps=30.0)
    assert annotated.shape == (480, 640, 3)
    assert np.any(annotated > 0)  # HUD drawn

    # 2. Render on frame with detected face & eyes
    mock_pts = [LandmarkPoint(0.3, 0.3), LandmarkPoint(0.4, 0.3), LandmarkPoint(0.35, 0.35)]
    eye = EyeLandmarks(
        contour_landmarks=mock_pts,
        inner_canthus=mock_pts[0],
        outer_canthus=mock_pts[1],
        top_eyelid=mock_pts[2],
        bottom_eyelid=mock_pts[2],
        bounding_box_px=(100, 100, 200, 160),
    )
    iris = IrisLandmarks(
        center=LandmarkPoint(0.35, 0.35),
        boundary_landmarks=mock_pts,
        center_px=(224, 168),
        radius_px=6.0,
    )
    detected_result = FaceLandmarksResult(
        face_detected=True,
        confidence=0.95,
        left_eye=eye,
        right_eye=eye,
        left_iris=iris,
        right_iris=iris,
        face_bounding_box_px=(50, 50, 400, 400),
        processing_time_ms=12.5,
    )
    annotated2 = visualizer.render(frame, detected_result, fps=29.5)
    assert annotated2.shape == (480, 640, 3)


def test_vision_pipeline_synthetic_blank_frame():
    """Verify VisionPipeline handles blank frame cleanly without crashing."""
    pipeline = VisionPipeline()
    blank_frame = np.zeros((480, 640, 3), dtype=np.uint8)

    result, annotated = pipeline.process_frame(blank_frame, render_visualization=True, fps=30.0)

    assert result.face_detected is False
    assert annotated is not None
    assert annotated.shape == (480, 640, 3)
    assert result.error_message is None

    pipeline.close()


def test_vision_pipeline_empty_frame():
    """Verify VisionPipeline handles None or empty frame input gracefully."""
    pipeline = VisionPipeline()

    result, annotated = pipeline.process_frame(None, render_visualization=True)
    assert result.face_detected is False
    assert result.error_message is not None
    assert annotated is None

    pipeline.close()
