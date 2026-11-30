"""Hand Gesture Detection and Communication Event Mapping Engine.

Uses 21 3D/2D hand landmarks to recognize intentional communication gestures:
- THUMBS_UP      -> "Yes, I agree."
- THUMBS_DOWN    -> "No, I disagree."
- OPEN_PALM      -> "I need help, please."
- POINTING_INDEX -> "I need water."
- CLOSED_FIST    -> "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!"
- OK_SIGN        -> "I am feeling okay."
- VICTORY_PEACE  -> "I need my medicine."
"""

import math
import time
from dataclasses import dataclass
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class GestureType(str, Enum):
    """Supported hand gesture classifications."""

    NONE = "NONE"
    THUMBS_UP = "THUMBS_UP"
    THUMBS_DOWN = "THUMBS_DOWN"
    OPEN_PALM = "OPEN_PALM"
    POINTING = "POINTING"
    CLOSED_FIST = "CLOSED_FIST"
    OK_SIGN = "OK_SIGN"
    VICTORY_PEACE = "VICTORY_PEACE"


@dataclass
class HandLandmarkPoint:
    """Normalized 2D/3D hand landmark coordinate."""

    x: float
    y: float
    z: float = 0.0


@dataclass
class GestureResult:
    """Outcome of gesture recognition and patient communication mapping."""

    gesture: GestureType
    confidence: float
    is_detected: bool
    label: str
    spoken_text: str
    category: str
    timestamp: float
    hand_landmarks_count: int = 0


class HandGestureDetector:
    """Analyzes 21 normalized hand landmarks to recognize communication gestures."""

    # Hand landmark index reference (MediaPipe Hands standard):
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20

    # Gesture to patient message mapping dictionary
    GESTURE_MAPPINGS = {
        GestureType.THUMBS_UP: {
            "label": "Yes",
            "spoken_text": "Yes, I agree.",
            "category": "COMMUNICATION",
        },
        GestureType.THUMBS_DOWN: {
            "label": "No",
            "spoken_text": "No, I disagree.",
            "category": "COMMUNICATION",
        },
        GestureType.OPEN_PALM: {
            "label": "Help",
            "spoken_text": "I need help, please.",
            "category": "COMMUNICATION",
        },
        GestureType.POINTING: {
            "label": "Water",
            "spoken_text": "I need water.",
            "category": "NEEDS",
        },
        GestureType.CLOSED_FIST: {
            "label": "EMERGENCY",
            "spoken_text": "EMERGENCY! IMMEDIATE ASSISTANCE NEEDED!",
            "category": "EMERGENCY",
        },
        GestureType.OK_SIGN: {
            "label": "Okay",
            "spoken_text": "I am feeling okay.",
            "category": "HEALTH",
        },
        GestureType.VICTORY_PEACE: {
            "label": "Medicine",
            "spoken_text": "I need my medicine.",
            "category": "NEEDS",
        },
    }

    def detect_gesture(
        self,
        landmarks: List[HandLandmarkPoint],
        now: Optional[float] = None,
    ) -> GestureResult:
        """Analyze hand landmarks and classify gesture.

        Args:
            landmarks: List of 21 HandLandmarkPoint objects.
            now: Optional epoch timestamp.

        Returns:
            GestureResult with classified GestureType and mapped communication text.
        """
        current_time = now or time.time()

        if not landmarks or len(landmarks) < 21:
            return GestureResult(
                gesture=GestureType.NONE,
                confidence=0.0,
                is_detected=False,
                label="None",
                spoken_text="",
                category="NONE",
                timestamp=current_time,
                hand_landmarks_count=len(landmarks) if landmarks else 0,
            )

        # 1. Determine extension state for each finger
        wrist = landmarks[self.WRIST]
        thumb_extended = self._is_thumb_extended(landmarks)
        index_extended = self._is_finger_extended(landmarks, self.INDEX_MCP, self.INDEX_PIP, self.INDEX_TIP)
        middle_extended = self._is_finger_extended(landmarks, self.MIDDLE_MCP, self.MIDDLE_PIP, self.MIDDLE_TIP)
        ring_extended = self._is_finger_extended(landmarks, self.RING_MCP, self.RING_PIP, self.RING_TIP)
        pinky_extended = self._is_finger_extended(landmarks, self.PINKY_MCP, self.PINKY_PIP, self.PINKY_TIP)

        # Distance between Thumb Tip and Index Tip
        thumb_index_dist = self._dist(landmarks[self.THUMB_TIP], landmarks[self.INDEX_TIP])
        wrist_middle_dist = self._dist(wrist, landmarks[self.MIDDLE_MCP])

        # Normalized tip distance
        norm_thumb_index_dist = thumb_index_dist / (wrist_middle_dist + 1e-6)

        # 2. Rule-based classification
        classified_gesture = GestureType.NONE
        confidence = 0.0

        # OK Sign: Thumb and Index tips touch, Middle/Ring/Pinky extended
        if norm_thumb_index_dist < 0.25 and middle_extended and ring_extended and pinky_extended:
            classified_gesture = GestureType.OK_SIGN
            confidence = max(0.85, 1.0 - norm_thumb_index_dist)

        # Thumbs Up: Thumb pointing up, fingers folded
        elif (
            thumb_extended
            and landmarks[self.THUMB_TIP].y < landmarks[self.THUMB_IP].y < landmarks[self.WRIST].y
            and not index_extended
            and not middle_extended
            and not ring_extended
            and not pinky_extended
        ):
            classified_gesture = GestureType.THUMBS_UP
            confidence = 0.94

        # Thumbs Down: Thumb pointing down, fingers folded
        elif (
            thumb_extended
            and landmarks[self.THUMB_TIP].y > landmarks[self.THUMB_IP].y > landmarks[self.WRIST].y
            and not index_extended
            and not middle_extended
            and not ring_extended
            and not pinky_extended
        ):
            classified_gesture = GestureType.THUMBS_DOWN
            confidence = 0.92

        # Open Palm: All 5 fingers extended
        elif thumb_extended and index_extended and middle_extended and ring_extended and pinky_extended:
            classified_gesture = GestureType.OPEN_PALM
            confidence = 0.96

        # Victory / Peace: Index & Middle extended, Ring & Pinky folded
        elif index_extended and middle_extended and not ring_extended and not pinky_extended:
            classified_gesture = GestureType.VICTORY_PEACE
            confidence = 0.90

        # Pointing Index: Only Index extended
        elif index_extended and not middle_extended and not ring_extended and not pinky_extended:
            classified_gesture = GestureType.POINTING
            confidence = 0.91

        # Closed Fist: All fingers folded
        elif not thumb_extended and not index_extended and not middle_extended and not ring_extended and not pinky_extended:
            classified_gesture = GestureType.CLOSED_FIST
            confidence = 0.93

        # Map classified gesture to communication message
        mapping = self.GESTURE_MAPPINGS.get(
            classified_gesture,
            {"label": "None", "spoken_text": "", "category": "NONE"},
        )

        return GestureResult(
            gesture=classified_gesture,
            confidence=round(confidence, 2),
            is_detected=(classified_gesture != GestureType.NONE),
            label=mapping["label"],
            spoken_text=mapping["spoken_text"],
            category=mapping["category"],
            timestamp=current_time,
            hand_landmarks_count=len(landmarks),
        )

    def _is_finger_extended(
        self,
        landmarks: List[HandLandmarkPoint],
        mcp_idx: int,
        pip_idx: int,
        tip_idx: int,
    ) -> bool:
        """Check if finger tip is extended away from MCP joint relative to wrist."""
        wrist = landmarks[self.WRIST]
        mcp = landmarks[mcp_idx]
        tip = landmarks[tip_idx]
        return self._dist(tip, wrist) > (self._dist(mcp, wrist) * 1.15)

    def _is_thumb_extended(self, landmarks: List[HandLandmarkPoint]) -> bool:
        """Check if thumb tip is extended away from Index MCP joint."""
        thumb_tip = landmarks[self.THUMB_TIP]
        index_mcp = landmarks[self.INDEX_MCP]
        wrist = landmarks[self.WRIST]
        return self._dist(thumb_tip, index_mcp) > (self._dist(wrist, index_mcp) * 0.55)

    @staticmethod
    def _dist(p1: HandLandmarkPoint, p2: HandLandmarkPoint) -> float:
        """Euclidean distance between two 3D/2D points."""
        return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2 + (p1.z - p2.z) ** 2)


# Global singleton instance
gesture_detector = HandGestureDetector()
