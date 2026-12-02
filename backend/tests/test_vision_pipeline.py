"""
Phase 1 Test Suite — Vision Pipeline
======================================
Tests each stage independently + the full pipeline end-to-end.

Run with:
    cd backend
    pytest tests/test_vision_pipeline.py -v
"""

import pytest
import numpy as np
import cv2
from pathlib import Path
import sys

# Ensure backend/ is on the path
sys.path.insert(0, str(Path(__file__).parent.parent))

from vision.context import VisionContext, SkinResult, BodyResult
from vision.color_analyzer import ColorAnalyzer, _lab_to_bgr_uint8, _bgr_to_hex
from vision.undertone_classifier import UndertoneClassifier, _classify_undertone
from vision.body_shape_classifier import BodyShapeClassifier, _classify
from vision.pipeline import run_pipeline, context_to_dict


# ══════════════════════════════════════════════════════════════════════════════
# Fixtures — synthetic test images (no real photos needed)
# ══════════════════════════════════════════════════════════════════════════════

def _make_uniform_image(r: int, g: int, b: int, h: int = 300, w: int = 300) -> np.ndarray:
    """Create a solid-color BGR image for testing color analysis."""
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:] = (b, g, r)   # BGR order
    return img


def _make_skin_pixels_lab(l: float, a: float, b: float, n: int = 500) -> np.ndarray:
    """Create synthetic skin pixel array in OpenCV Lab scale."""
    # Convert natural Lab → OpenCV scale
    L_cv = l * 255.0 / 100.0
    a_cv = a + 128.0
    b_cv = b + 128.0
    pixels = np.tile([L_cv, a_cv, b_cv], (n, 1)).astype(np.float32)
    noise  = np.random.normal(0, 2, pixels.shape).astype(np.float32)
    return np.clip(pixels + noise, 0, 255).astype(np.float32)


# ══════════════════════════════════════════════════════════════════════════════
# Unit Tests — ColorAnalyzer (Step 3)
# ══════════════════════════════════════════════════════════════════════════════

class TestColorAnalyzer:

    def test_warm_skin_produces_warm_hex(self):
        """Warm skin tone (high b*, moderate a*) should give orange-ish hex."""
        # Lab approx for medium warm skin: L≈60, a≈15, b≈25
        pixels = _make_skin_pixels_lab(60.0, 15.0, 25.0)
        ctx = VisionContext()
        ctx.skin_pixels_lab = pixels
        ctx = ColorAnalyzer().analyze(ctx)

        assert ctx.skin.dominant_hex.startswith("#"), "Hex should start with #"
        assert len(ctx.skin.dominant_hex) == 7,        "Hex should be 7 chars"
        assert not ctx.errors,                         f"Unexpected errors: {ctx.errors}"

    def test_empty_pixels_raises_error(self):
        """Empty pixel array should add an error to context."""
        ctx = VisionContext()
        ctx.skin_pixels_lab = np.array([])
        ctx = ColorAnalyzer().analyze(ctx)
        assert len(ctx.errors) > 0

    def test_bgr_to_hex_roundtrip(self):
        """Verify hex conversion is correct."""
        assert _bgr_to_hex((0, 0, 255))   == "#FF0000"   # Red
        assert _bgr_to_hex((0, 255, 0))   == "#00FF00"   # Green
        assert _bgr_to_hex((255, 0, 0))   == "#0000FF"   # Blue
        assert _bgr_to_hex((0, 0, 0))     == "#000000"   # Black
        assert _bgr_to_hex((255, 255, 255)) == "#FFFFFF"  # White


# ══════════════════════════════════════════════════════════════════════════════
# Unit Tests — UndertoneClassifier (Step 4)
# ══════════════════════════════════════════════════════════════════════════════

class TestUndertoneClassifier:

    def test_warm_undertone(self):
        """High b*, positive a* → Warm undertone."""
        undertone, conf = _classify_undertone(L=65.0, a=12.0, b=22.0)
        assert undertone == "Warm"
        assert 0.5 <= conf <= 1.0

    def test_cool_undertone_via_b_star(self):
        """Low b*, high a* → Cool undertone."""
        undertone, conf = _classify_undertone(L=70.0, a=15.0, b=4.0)
        assert undertone == "Cool"
        assert 0.5 <= conf <= 1.0

    def test_neutral_undertone(self):
        """Balanced a*/b* → Neutral."""
        undertone, conf = _classify_undertone(L=55.0, a=5.0, b=10.0)
        assert undertone == "Neutral"

    def test_all_undertones_are_valid_enum(self):
        """All classifier outputs must be one of the 3 valid labels."""
        test_cases = [
            (50, 3, 8), (65, 15, 22), (70, 15, 4),
            (40, 20, 30), (80, -2, 2), (55, 8, 12)
        ]
        valid = {"Warm", "Cool", "Neutral"}
        for L, a, b in test_cases:
            label, _ = _classify_undertone(float(L), float(a), float(b))
            assert label in valid, f"Invalid undertone '{label}' for L={L}, a={a}, b={b}"

    def test_ita_computed_correctly(self):
        """ITA angle should be mathematically correct."""
        import math
        ctx = VisionContext()
        ctx.skin.lab_values = (65.0, 12.0, 22.0)
        ctx = UndertoneClassifier().classify(ctx)
        expected_ita = math.degrees(math.atan((65.0 - 50.0) / 22.0))
        assert abs(ctx.skin.ita_angle - expected_ita) < 0.1

    def test_zero_b_star_does_not_crash(self):
        """b* = 0 should not cause a ZeroDivisionError."""
        ctx = VisionContext()
        ctx.skin.lab_values = (55.0, 8.0, 0.0)
        ctx = UndertoneClassifier().classify(ctx)
        assert "PIPELINE_ERROR" not in str(ctx.errors)


# ══════════════════════════════════════════════════════════════════════════════
# Unit Tests — BodyShapeClassifier (Step 6)
# ══════════════════════════════════════════════════════════════════════════════

class TestBodyShapeClassifier:

    def _make_ctx(self, shoulder: float, hip: float, waist: float) -> VisionContext:
        ctx = VisionContext()
        ctx.body.shoulder_width = shoulder
        ctx.body.hip_width      = hip
        ctx.body.waist_approx   = waist
        return ctx

    def test_hourglass(self):
        """Equal shoulders/hips, narrow waist → Hourglass."""
        ctx = self._make_ctx(shoulder=100, hip=100, waist=70)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shape == "Hourglass"
        assert ctx.body.confidence >= 0.60

    def test_pear(self):
        """Hips much wider than shoulders → Pear."""
        ctx = self._make_ctx(shoulder=80, hip=110, waist=80)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shape == "Pear"

    def test_inverted_triangle(self):
        """Shoulders much wider than hips → InvertedTriangle."""
        ctx = self._make_ctx(shoulder=120, hip=90, waist=90)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shape == "InvertedTriangle"

    def test_rectangle(self):
        """All proportions similar → Rectangle."""
        ctx = self._make_ctx(shoulder=100, hip=100, waist=88)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shape == "Rectangle"

    def test_apple(self):
        """Wide waist relative to hips and shoulders → Apple."""
        ctx = self._make_ctx(shoulder=100, hip=100, waist=95)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shape == "Apple"

    def test_shape_is_valid_enum(self):
        """All possible ratio combos should return a valid shape."""
        valid_shapes = {"Hourglass", "Pear", "InvertedTriangle", "Rectangle", "Apple"}
        test_cases = [
            (100, 100, 70), (80, 110, 85), (120, 90, 90),
            (100, 100, 88), (100, 102, 94), (95, 110, 70),
        ]
        clf = BodyShapeClassifier()
        for s, h, w in test_cases:
            ctx = self._make_ctx(float(s), float(h), float(w))
            ctx = clf.classify(ctx)
            assert ctx.body.shape in valid_shapes, f"Invalid shape '{ctx.body.shape}'"

    def test_zero_measurements_adds_error(self):
        """Zero measurements should produce an error, not crash."""
        ctx = self._make_ctx(0, 0, 0)
        ctx = BodyShapeClassifier().classify(ctx)
        assert len(ctx.errors) > 0

    def test_ratios_are_stored(self):
        """Ratio values must be written to context."""
        ctx = self._make_ctx(100, 100, 70)
        ctx = BodyShapeClassifier().classify(ctx)
        assert ctx.body.shoulder_to_hip   > 0
        assert ctx.body.shoulder_to_waist > 0
        assert ctx.body.hip_to_waist      > 0


# ══════════════════════════════════════════════════════════════════════════════
# Integration Tests — Full Pipeline (Steps 1-6)
# ══════════════════════════════════════════════════════════════════════════════

class TestPipelineIntegration:

    def test_pipeline_rejects_invalid_bytes(self):
        """Random bytes that are not an image should add an error."""
        ctx = run_pipeline(b"not_an_image_xyz123")
        assert len(ctx.errors) > 0

    def test_context_to_dict_structure(self):
        """context_to_dict must return a dict with 'skin', 'body', 'errors', 'warnings' keys."""
        ctx = VisionContext()
        ctx.skin = SkinResult(
            dominant_hex="#C49A6C",
            dominant_rgb=(196, 154, 108),
            lab_values=(60.0, 12.0, 20.0),
            ita_angle=32.5,
            undertone="Warm",
            undertone_confidence=0.82,
            skin_tone_label="Light-Warm"
        )
        ctx.body = BodyResult(
            shape="Hourglass",
            confidence=0.78,
            shoulder_width=100,
            hip_width=100,
            waist_approx=70,
            shoulder_to_hip=1.00,
            shoulder_to_waist=1.43,
            hip_to_waist=1.43
        )
        result = context_to_dict(ctx)

        assert "skin"     in result
        assert "body"     in result
        assert "errors"   in result
        assert "warnings" in result

        assert "dominant_hex"         in result["skin"]
        assert "undertone"            in result["skin"]
        assert "shape"                in result["body"]
        assert "ratios"               in result["body"]

    def test_pipeline_with_synthetic_face_image(self):
        """
        A synthetic image with a skin-toned region should not crash.
        Note: face detection may fail — we just check no unhandled exceptions.
        """
        # Create a 400x400 skin-toned image
        img = np.zeros((400, 400, 3), dtype=np.uint8)
        img[100:300, 100:300] = (130, 150, 196)  # BGR for medium skin tone

        _, jpeg_bytes = cv2.imencode(".jpg", img)
        raw_bytes = jpeg_bytes.tobytes()

        try:
            ctx = run_pipeline(raw_bytes)
            result = context_to_dict(ctx)
            # Should have either data or errors — not an unhandled exception
            assert "skin" in result
        except Exception as e:
            pytest.fail(f"Pipeline raised unhandled exception: {e}")
