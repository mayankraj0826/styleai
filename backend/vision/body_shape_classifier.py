"""
Step 6 — BodyShapeClassifier
-----------------------------
Computes body shape ratios from the shoulder/hip/waist measurements
extracted by PoseEstimator and classifies into 5 canonical body shapes.

Inputs:  context.body.shoulder_width
         context.body.hip_width
         context.body.waist_approx
Outputs: context.body.shape        (Hourglass | Pear | InvertedTriangle | Rectangle | Apple)
         context.body.confidence
         context.body.shoulder_to_hip, shoulder_to_waist, hip_to_waist
"""

from vision.context import VisionContext

# ── Ratio decision thresholds ─────────────────────────────────────────────────
# Derived from established fashion literature and body-measurement studies.

# S2H = shoulder_width / hip_width
# H2W = hip_width / waist_approx
# S2W = shoulder_width / waist_approx

_SHAPES = {
    # Shape:  (label, description)
    "Hourglass":         "Shoulders ≈ hips, well-defined waist",
    "Pear":              "Hips wider than shoulders",
    "InvertedTriangle":  "Shoulders wider than hips",
    "Rectangle":         "Shoulders ≈ waist ≈ hips (straight)",
    "Apple":             "Waist ≈ or wider than hips & shoulders",
}


def _classify(S2H: float, S2W: float, H2W: float) -> tuple[str, float]:
    """
    Rule-based body shape classifier.

    Returns (shape_label, confidence_0_to_1).
    Rules are evaluated in priority order; first match wins.

    Rationale for each rule:
      HOURGLASS:          S2H near 1.0 (balanced) AND waist clearly narrower (H2W ≥ 1.25)
      PEAR:               Hips clearly wider than shoulders (S2H < 0.88)
      INVERTED TRIANGLE:  Shoulders clearly wider than hips (S2H > 1.15)
      APPLE:              Waist not much narrower than hips (H2W < 1.12) — fullness around middle
      RECTANGLE:          All proportions within ±10% of each other
    """

    # ── 1. Hourglass ─────────────────────────────────────────────────────────
    if 0.90 <= S2H <= 1.10 and H2W >= 1.25:
        # Confidence rises with waist definition
        conf = min(0.95, 0.65 + (H2W - 1.25) * 1.2 + (1.0 - abs(S2H - 1.0)) * 0.2)
        return "Hourglass", round(conf, 2)

    # ── 2. Pear ──────────────────────────────────────────────────────────────
    if S2H < 0.88:
        conf = min(0.95, 0.60 + (0.88 - S2H) * 2.5)
        return "Pear", round(conf, 2)

    # ── 3. Inverted Triangle ─────────────────────────────────────────────────
    if S2H > 1.15:
        conf = min(0.95, 0.60 + (S2H - 1.15) * 2.5)
        return "InvertedTriangle", round(conf, 2)

    # ── 4. Apple ─────────────────────────────────────────────────────────────
    if H2W < 1.12 and S2W < 1.12:
        conf = min(0.90, 0.55 + (1.12 - H2W) * 2.0)
        return "Apple", round(conf, 2)

    # ── 5. Rectangle (default) ───────────────────────────────────────────────
    # All ratios within ±12% of 1.0
    spread = max(abs(S2H - 1.0), abs(H2W - 1.0), abs(S2W - 1.0))
    conf   = min(0.85, 0.55 + (0.15 - spread) * 2.0) if spread < 0.15 else 0.55
    return "Rectangle", round(conf, 2)


class BodyShapeClassifier:
    """
    Classifies body shape from three body measurement ratios.

    The five canonical shapes and their typical ratio signatures:

    ┌─────────────────────┬───────────┬───────────┬───────────┐
    │ Shape               │   S2H     │   S2W     │   H2W     │
    ├─────────────────────┼───────────┼───────────┼───────────┤
    │ Hourglass           │ ≈ 1.00    │ > 1.20    │ > 1.25    │
    │ Pear                │ < 0.88    │ any       │ > 1.15    │
    │ Inverted Triangle   │ > 1.15    │ > 1.20    │ any       │
    │ Rectangle           │ 0.88–1.15 │ 0.88–1.12 │ 0.88–1.20 │
    │ Apple               │ ≈ 1.00    │ < 1.12    │ < 1.12    │
    └─────────────────────┴───────────┴───────────┴───────────┘
    """

    def classify(self, ctx: VisionContext) -> VisionContext:
        s = ctx.body.shoulder_width
        h = ctx.body.hip_width
        w = ctx.body.waist_approx

        if s == 0 or h == 0 or w == 0:
            ctx.errors.append("BodyShapeClassifier: zero measurement — PoseEstimator may have failed.")
            return ctx

        # ── Compute ratios ────────────────────────────────────────────────────
        S2H = round(s / h, 4)
        S2W = round(s / w, 4)
        H2W = round(h / w, 4)

        # ── Classify ──────────────────────────────────────────────────────────
        shape, confidence = _classify(S2H, S2W, H2W)

        # ── Write outputs ─────────────────────────────────────────────────────
        ctx.body.shape              = shape
        ctx.body.confidence         = confidence
        ctx.body.shoulder_to_hip    = S2H
        ctx.body.shoulder_to_waist  = S2W
        ctx.body.hip_to_waist       = H2W

        return ctx
