"""
Pipeline Orchestrator
---------------------
Chains all 6 vision steps in order.
Returns a fully populated VisionContext.

Usage (standalone test):
    python -m vision.pipeline --image path/to/photo.jpg

Usage (from FastAPI):
    from vision.pipeline import run_pipeline
    ctx = run_pipeline(image_bytes)
"""

import sys
import json
import time
import numpy as np
import cv2
from pathlib import Path

from vision.context import VisionContext
from vision.face_detector import FaceDetector
from vision.skin_extractor import SkinExtractor
from vision.color_analyzer import ColorAnalyzer
from vision.undertone_classifier import UndertoneClassifier
from vision.pose_estimator import PoseEstimator
from vision.body_shape_classifier import BodyShapeClassifier

# ── Module-level singletons (loaded once per process) ─────────────────────────
_face_detector    = FaceDetector()
_skin_extractor   = SkinExtractor()
_color_analyzer   = ColorAnalyzer()
_undertone_clf    = UndertoneClassifier()
_pose_estimator   = PoseEstimator()
_body_shape_clf   = BodyShapeClassifier()


def run_pipeline(image_bytes: bytes) -> VisionContext:
    """
    Run the complete 6-step vision pipeline on raw image bytes.

    Args:
        image_bytes: Raw bytes of a JPEG/PNG/WebP image.

    Returns:
        VisionContext with all fields populated.
        ctx.errors contains any fatal errors (empty on success).
        ctx.warnings contains non-fatal warnings.
    """
    t0 = time.perf_counter()

    # ── Decode image ──────────────────────────────────────────────────────────
    np_arr = np.frombuffer(image_bytes, np.uint8)
    image_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if image_bgr is None:
        ctx = VisionContext()
        ctx.errors.append("PIPELINE_ERROR: Could not decode image. Ensure the file is a valid JPEG/PNG/WebP.")
        return ctx

    ctx = VisionContext(image_bgr=image_bgr)

    # ── Step 1: Face Detection ────────────────────────────────────────────────
    ctx = _face_detector.detect(ctx)
    if ctx.errors:
        return ctx   # Fatal — cannot proceed without face

    # ── Step 2: Skin Extraction ───────────────────────────────────────────────
    ctx = _skin_extractor.extract(ctx)
    if ctx.errors:
        return ctx

    # ── Step 3: Color Analysis (K-Means on Lab) ───────────────────────────────
    ctx = _color_analyzer.analyze(ctx)
    if ctx.errors:
        return ctx

    # ── Step 4: Undertone Classification (ITA°) ───────────────────────────────
    ctx = _undertone_clf.classify(ctx)

    # ── Step 5: Pose Estimation (MediaPipe) ───────────────────────────────────
    ctx = _pose_estimator.estimate(ctx)
    # Note: pose errors are NOT fatal — we can still return skin analysis
    # but we flag body shape as "Unknown"
    if "NO_POSE_DETECTED" in ctx.errors:
        ctx.body.shape = "Unknown"
        ctx.errors.remove("NO_POSE_DETECTED")
        ctx.warnings.append("Body shape could not be determined — no pose detected. Please upload a full-body photo.")

    # ── Step 6: Body Shape Classification ────────────────────────────────────
    if ctx.body.shape != "Unknown":
        ctx = _body_shape_clf.classify(ctx)

    return ctx


def _to_python_type(val):
    """Recursively convert numpy types to native Python types for JSON/Pydantic serialization."""
    if isinstance(val, (np.floating, float)):
        return float(val)
    elif isinstance(val, (np.integer, int)):
        return int(val)
    elif isinstance(val, (np.bool_, bool)):
        return bool(val)
    elif isinstance(val, dict):
        return {k: _to_python_type(v) for k, v in val.items()}
    elif isinstance(val, (list, tuple)):
        return [_to_python_type(v) for v in val]
    return val


def context_to_dict(ctx: VisionContext) -> dict:
    """Serialize VisionContext to a plain dict (JSON-serializable)."""
    raw_dict = {
        "skin": {
            "dominant_hex":          str(ctx.skin.dominant_hex),
            "dominant_rgb":          {"r": int(ctx.skin.dominant_rgb[0]),
                                      "g": int(ctx.skin.dominant_rgb[1]),
                                      "b": int(ctx.skin.dominant_rgb[2])},
            "undertone":             str(ctx.skin.undertone),
            "undertone_confidence":  float(ctx.skin.undertone_confidence),
            "ita_angle":             float(ctx.skin.ita_angle),
            "skin_tone_label":       str(ctx.skin.skin_tone_label),
            "lab_values": {
                "L":  float(ctx.skin.lab_values[0]),
                "a":  float(ctx.skin.lab_values[1]),
                "b":  float(ctx.skin.lab_values[2]),
            },
        },
        "body": {
            "shape":              str(ctx.body.shape),
            "confidence":         float(ctx.body.confidence),
            "ratios": {
                "shoulder_to_hip":    float(ctx.body.shoulder_to_hip),
                "shoulder_to_waist":  float(ctx.body.shoulder_to_waist),
                "hip_to_waist":       float(ctx.body.hip_to_waist),
            },
            "measurements_px": {
                "shoulder_width": float(ctx.body.shoulder_width),
                "hip_width":      float(ctx.body.hip_width),
                "waist_approx":   float(ctx.body.waist_approx),
            },
            "landmark_visibility": ctx.body.landmark_visibility,
        },
        "errors":   ctx.errors,
        "warnings": ctx.warnings,
    }
    return _to_python_type(raw_dict)


# ── CLI entry point for standalone testing ────────────────────────────────────
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="StyleAI Vision Pipeline — standalone test")
    parser.add_argument("--image", required=True, help="Path to input image (JPEG/PNG/WebP)")
    args = parser.parse_args()

    img_path = Path(args.image)
    if not img_path.exists():
        print(f"[ERROR] File not found: {img_path}")
        sys.exit(1)

    print(f"[StyleAI] Running pipeline on: {img_path.name}")
    t_start = time.perf_counter()

    with open(img_path, "rb") as f:
        raw_bytes = f.read()

    ctx = run_pipeline(raw_bytes)
    elapsed_ms = round((time.perf_counter() - t_start) * 1000, 1)

    result = context_to_dict(ctx)
    result["processing_time_ms"] = elapsed_ms

    print(json.dumps(result, indent=2))

    if ctx.errors:
        print(f"\n[ERRORS] {ctx.errors}")
        sys.exit(1)
    else:
        print(f"\n✅ Pipeline completed in {elapsed_ms} ms")
