"""
Step 4 — UndertoneClassifier
-----------------------------
Classifies the skin undertone as Warm, Cool, or Neutral using:
  1. ITA° (Individual Typology Angle) computed from CIE Lab L* and b*.
  2. a* / b* channel analysis for hue direction.

Inputs:  context.skin.lab_values  (L*, a*, b*) in natural CIE Lab scale
Outputs: context.skin.undertone             (Warm | Cool | Neutral)
         context.skin.undertone_confidence  (0.0 – 1.0)
         context.skin.ita_angle             (degrees)
         context.skin.skin_tone_label       (e.g., "Medium-Warm")
"""

import math
from vision.context import VisionContext

# ── ITA° reference ranges ─────────────────────────────────────────────────────
# Derived from Del Bino et al. (2006) and Ly et al. (2020)
#   ITA > 55°  → Very Light
#   28° – 55°  → Light
#   10° – 28°  → Intermediate
# −30° – 10°   → Tan
# −55° – −30°  → Brown
#   < −55°     → Dark

_ITA_LABELS = [
    ( 55.0,  float('inf'), "Very Light"),
    ( 28.0,  55.0,         "Light"),
    ( 10.0,  28.0,         "Intermediate"),
    (-30.0,  10.0,         "Tan"),
    (-55.0, -30.0,         "Brown"),
    (float('-inf'), -55.0, "Dark"),
]

# ── Undertone classification rules ────────────────────────────────────────────
# Based on a* (red-green axis) and b* (yellow-blue axis) in CIE Lab.
# Warm undertone: skin has golden/peachy/yellow cast  → b* relatively high
# Cool undertone: skin has pink/rosy/blue cast         → a* relatively high, b* low
# Neutral: balanced

def _classify_undertone(L: float, a: float, b: float) -> tuple[str, float]:
    """
    Returns (undertone_label, confidence_score).

    Decision logic (ordered priority):
      WARM   if b* > 15 AND a* > 2   → strong yellow-red cast
      COOL   if b* < 8  AND a* > 8   → pink/rosy cast dominates
      COOL   if b* < 5               → clear blue-pink cast
      WARM   if b* > 10 AND a* >= 0  → moderate yellow cast
      NEUTRAL otherwise
    """
    if b > 15 and a > 2:
        conf = min(1.0, (b - 15) / 20.0 + (a - 2) / 10.0)
        return "Warm", round(min(conf, 0.95), 2)

    if b < 8 and a > 8:
        conf = min(1.0, (8 - b) / 8.0 + (a - 8) / 15.0)
        return "Cool", round(min(conf, 0.95), 2)

    if b < 5:
        conf = min(1.0, (5 - b) / 5.0 + 0.4)
        return "Cool", round(min(conf, 0.90), 2)

    if b > 10 and a >= 0:
        conf = min(1.0, (b - 10) / 15.0 + 0.5)
        return "Warm", round(min(conf, 0.85), 2)

    # Neutral — confidence proportional to "centrality"
    neutrality = 1.0 - (abs(b - 10) / 10.0 + abs(a - 5) / 10.0) / 2.0
    return "Neutral", round(max(0.50, min(neutrality, 0.80)), 2)


def _skin_tone_label(ita: float, undertone: str) -> str:
    """Map ITA range + undertone to a human-readable label."""
    for lo, hi, depth in _ITA_LABELS:
        if lo <= ita < hi:
            return f"{depth}-{undertone}"
    return f"Unknown-{undertone}"


class UndertoneClassifier:
    """
    Classifies skin undertone using the ITA° formula and Lab channel heuristics.

    ITA formula:
      ITA° = arctan( (L* - 50) / b* ) × (180 / π)

    The ITA gives an overall skin depth (light ↔ dark).
    The a*/b* channel values determine the warm/cool/neutral tonal direction.
    """

    def classify(self, ctx: VisionContext) -> VisionContext:
        L, a, b = ctx.skin.lab_values

        if L == 0.0 and a == 0.0 and b == 0.0:
            ctx.errors.append("UndertoneClassifier: lab_values are all zero.")
            return ctx

        # ── ITA° computation ──────────────────────────────────────────────────
        # Guard against division by zero (b* == 0)
        if abs(b) < 1e-6:
            b_safe = 1e-6
        else:
            b_safe = b

        ita_radians = math.atan((L - 50.0) / b_safe)
        ita_degrees = round(math.degrees(ita_radians), 2)

        # ── Undertone classification ──────────────────────────────────────────
        undertone, confidence = _classify_undertone(L, a, b)

        # ── Skin tone depth label ─────────────────────────────────────────────
        label = _skin_tone_label(ita_degrees, undertone)

        # ── Write outputs ─────────────────────────────────────────────────────
        ctx.skin.ita_angle              = ita_degrees
        ctx.skin.undertone              = undertone
        ctx.skin.undertone_confidence   = confidence
        ctx.skin.skin_tone_label        = label

        return ctx
