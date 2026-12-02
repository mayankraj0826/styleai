"""
VisionContext — shared dataclass passed between pipeline stages.
Each stage reads its inputs from context and writes its outputs back.
"""

from dataclasses import dataclass, field
from typing import Optional
import numpy as np


@dataclass
class SkinResult:
    dominant_hex: str = ""
    dominant_rgb: tuple = (0, 0, 0)
    lab_values: tuple = (0.0, 0.0, 0.0)   # (L*, a*, b*)
    ita_angle: float = 0.0
    undertone: str = ""                    # Warm | Cool | Neutral
    undertone_confidence: float = 0.0
    skin_tone_label: str = ""


@dataclass
class BodyResult:
    shape: str = ""                        # Hourglass | Pear | InvertedTriangle | Rectangle | Apple
    confidence: float = 0.0
    shoulder_width: float = 0.0
    hip_width: float = 0.0
    waist_approx: float = 0.0
    shoulder_to_hip: float = 0.0
    shoulder_to_waist: float = 0.0
    hip_to_waist: float = 0.0
    landmark_visibility: dict = field(default_factory=dict)


@dataclass
class VisionContext:
    # Raw input
    image_bgr: Optional[np.ndarray] = None     # Original BGR image

    # Step 1 output — face detection
    face_bbox: Optional[tuple] = None          # (x, y, w, h)
    face_confidence: float = 0.0

    # Step 2 output — skin extraction
    skin_mask: Optional[np.ndarray] = None
    face_roi_bgr: Optional[np.ndarray] = None
    skin_pixels_lab: Optional[np.ndarray] = None

    # Step 3+4 output — color analysis + undertone
    skin: SkinResult = field(default_factory=SkinResult)

    # Step 5+6 output — pose + body shape
    body: BodyResult = field(default_factory=BodyResult)
    pose_landmarks_raw: Optional[object] = None  # mediapipe NormalizedLandmarkList

    # Errors / warnings accumulated during pipeline
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
