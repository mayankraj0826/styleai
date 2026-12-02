"""
Step 5 — PoseEstimator
-----------------------
Runs MediaPipe Pose (Tasks API) on the full image and extracts the key body landmarks
needed for body shape ratio computation in Step 6.

Inputs:  context.image_bgr
Outputs: context.pose_landmarks_raw   (MediaPipe NormalizedLandmarkList)
         context.body.shoulder_width
         context.body.hip_width
         context.body.waist_approx
         context.body.landmark_visibility  (dict)
"""

import cv2
import numpy as np
from pathlib import Path
import mediapipe as mp
from mediapipe.tasks import python as mp_python
from mediapipe.tasks.python import vision as mp_vision

from vision.context import VisionContext

# ── MediaPipe landmark indices (33-point pose landmark model) ──────────────────
_LM = {
    "left_shoulder":  11,
    "right_shoulder": 12,
    "left_hip":       23,
    "right_hip":      24,
    "left_knee":      25,
    "right_knee":     26,
    "left_ankle":     27,
    "right_ankle":    28,
    "left_elbow":     13,
    "right_elbow":    14,
}

_VISIBILITY_THRESHOLD = 0.5   # landmarks below this are considered unreliable
_MODEL_PATH = Path(__file__).parent / "weights" / "pose_landmarker_full.task"


def _pixel_distance(lm_a, lm_b, img_w: int, img_h: int) -> float:
    """Euclidean pixel distance between two normalized landmarks."""
    ax, ay = lm_a.x * img_w, lm_a.y * img_h
    bx, by = lm_b.x * img_w, lm_b.y * img_h
    return float(np.sqrt((ax - bx) ** 2 + (ay - by) ** 2))


class PoseEstimator:
    """
    Extracts body measurement proxies from MediaPipe PoseLandmarker landmarks.
    """

    def __init__(self, min_detection_confidence: float = 0.5):
        self.min_detection_confidence = min_detection_confidence
        self.model_path = _MODEL_PATH

    def estimate(self, ctx: VisionContext) -> VisionContext:
        if ctx.image_bgr is None:
            ctx.errors.append("PoseEstimator: image_bgr is None.")
            return ctx

        if not self.model_path.exists():
            ctx.errors.append(f"NO_POSE_DETECTED: Model file not found at {self.model_path}")
            return ctx

        img_h, img_w = ctx.image_bgr.shape[:2]

        # Convert BGR to RGB MediaPipe Image
        image_rgb = cv2.cvtColor(ctx.image_bgr, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=image_rgb)

        base_options = mp_python.BaseOptions(model_asset_path=str(self.model_path))
        options = mp_vision.PoseLandmarkerOptions(
            base_options=base_options,
            running_mode=mp_vision.RunningMode.IMAGE,
            min_pose_detection_confidence=self.min_detection_confidence
        )

        try:
            with mp_vision.PoseLandmarker.create_from_options(options) as landmarker:
                results = landmarker.detect(mp_image)
        except Exception as e:
            ctx.errors.append(f"NO_POSE_DETECTED: Pose landmarker error: {e}")
            return ctx

        if not results.pose_landmarks or len(results.pose_landmarks) == 0:
            ctx.errors.append("NO_POSE_DETECTED")
            return ctx

        # First pose detected
        lms = results.pose_landmarks[0]
        ctx.pose_landmarks_raw = lms

        # ── Visibility check ────────────────────────────────────────────────────
        vis = {}
        for name, idx in _LM.items():
            # In Tasks API, visibility is present in normalized landmark
            visibility = getattr(lms[idx], 'visibility', 1.0)
            vis[name] = (visibility if visibility is not None else 1.0) >= _VISIBILITY_THRESHOLD
        ctx.body.landmark_visibility = vis

        # ── Shoulder width ───────────────────────────────────────────────────────
        ls = lms[_LM["left_shoulder"]]
        rs = lms[_LM["right_shoulder"]]
        if vis["left_shoulder"] and vis["right_shoulder"]:
            shoulder_w = _pixel_distance(ls, rs, img_w, img_h)
        elif vis["left_shoulder"] or vis["right_shoulder"]:
            visible_s = ls if vis["left_shoulder"] else rs
            half_w = abs(visible_s.x - 0.5) * img_w
            shoulder_w = half_w * 2
            ctx.warnings.append("PoseEstimator: one shoulder landmark not visible — shoulder width estimated.")
        else:
            ctx.warnings.append("PoseEstimator: both shoulder landmarks not visible — body shape may be inaccurate.")
            shoulder_w = img_w * 0.35

        # ── Hip width ────────────────────────────────────────────────────────────
        lh = lms[_LM["left_hip"]]
        rh = lms[_LM["right_hip"]]
        if vis["left_hip"] and vis["right_hip"]:
            hip_w = _pixel_distance(lh, rh, img_w, img_h)
        elif vis["left_hip"] or vis["right_hip"]:
            visible_h = lh if vis["left_hip"] else rh
            half_w = abs(visible_h.x - 0.5) * img_w
            hip_w  = half_w * 2
            ctx.warnings.append("PoseEstimator: one hip landmark not visible — hip width estimated.")
        else:
            ctx.warnings.append("PoseEstimator: both hip landmarks not visible.")
            hip_w = img_w * 0.30

        # ── Waist approximation ──────────────────────────────────────────────────
        waist_approx = (shoulder_w + hip_w) / 2.0 * 0.85

        # ── Write outputs ────────────────────────────────────────────────────────
        ctx.body.shoulder_width = round(shoulder_w, 2)
        ctx.body.hip_width      = round(hip_w, 2)
        ctx.body.waist_approx   = round(waist_approx, 2)

        return ctx
