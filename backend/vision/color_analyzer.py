"""
Step 3 — ColorAnalyzer
-----------------------
Runs K-Means clustering (k=3) on the CIE Lab skin pixel array,
picks the dominant cluster centroid, and converts it back to Hex + RGB.

Inputs:  context.skin_pixels_lab  (N×3 array in CIE Lab, float32 0-255 range)
Outputs: context.skin.dominant_hex
         context.skin.dominant_rgb
         context.skin.lab_values   (L*, a*, b*)
"""

import cv2
import numpy as np
from sklearn.cluster import KMeans
from vision.context import VisionContext

_N_CLUSTERS    = 3
_KMEANS_ITERS  = 10
_KMEANS_TRIALS = 3    # n_init


def _lab_to_bgr_uint8(lab_pixel: np.ndarray) -> tuple:
    """
    Convert a single CIE Lab pixel (float, OpenCV 0-255 scale) → BGR uint8.
    OpenCV Lab scale: L* ∈ [0,100]→[0,255], a* ∈ [-127,127]→[0,255], b* same.
    """
    # numpy 2.x: ensure C-contiguous array for cv2.cvtColor
    lab = np.ascontiguousarray([[lab_pixel]], dtype=np.float32)
    bgr = cv2.cvtColor(lab, cv2.COLOR_Lab2BGR)          # returns float32 [0,1]
    bgr_uint8 = (bgr[0, 0] * 255).clip(0, 255).astype(np.uint8)
    return tuple(int(v) for v in bgr_uint8)             # (B, G, R)


def _bgr_to_hex(bgr: tuple) -> str:
    b, g, r = bgr
    return f"#{r:02X}{g:02X}{b:02X}"


def _lab_to_natural_scale(lab_pixel: np.ndarray) -> tuple:
    """
    Convert OpenCV Lab (0-255 float) → natural CIE Lab scale:
      L* ∈ [0, 100], a* ∈ [-128, 127], b* ∈ [-128, 127]
    """
    L = lab_pixel[0] * 100.0 / 255.0
    a = lab_pixel[1] - 128.0
    b = lab_pixel[2] - 128.0
    return (round(L, 2), round(a, 2), round(b, 2))


class ColorAnalyzer:
    """
    Identifies the dominant skin color using K-Means on CIE Lab pixel array.

    Why CIE Lab?
      - Perceptually uniform — Euclidean distance ≈ perceived color difference.
      - K-Means clusters correspond to visually distinct skin tones.
      - More accurate than RGB or HSV for skin tone grouping.

    Cluster selection:
      - Run KMeans with k=3.
      - Count pixels in each cluster.
      - Select the centroid of the LARGEST cluster as "dominant."
    """

    def __init__(self, n_clusters: int = _N_CLUSTERS):
        self.n_clusters = n_clusters

    def analyze(self, ctx: VisionContext) -> VisionContext:
        if ctx.skin_pixels_lab is None or len(ctx.skin_pixels_lab) == 0:
            ctx.errors.append("ColorAnalyzer: skin_pixels_lab is empty.")
            return ctx

        pixels = ctx.skin_pixels_lab  # (N, 3) float32

        # ── K-Means clustering ─────────────────────────────────────────────────
        n_clusters = min(self.n_clusters, len(pixels))
        kmeans = KMeans(
            n_clusters=n_clusters,
            max_iter=_KMEANS_ITERS,
            n_init=_KMEANS_TRIALS,
            random_state=42
        )
        kmeans.fit(pixels)

        # ── Pick dominant cluster (largest by pixel count) ─────────────────────
        labels, counts = np.unique(kmeans.labels_, return_counts=True)
        dominant_idx   = labels[np.argmax(counts)]
        dominant_lab   = kmeans.cluster_centers_[dominant_idx]   # OpenCV scale

        # ── Convert dominant centroid → BGR → Hex + RGB ────────────────────────
        dominant_bgr = _lab_to_bgr_uint8(dominant_lab)
        dominant_hex = _bgr_to_hex(dominant_bgr)
        dominant_rgb = (dominant_bgr[2], dominant_bgr[1], dominant_bgr[0])  # R, G, B

        # Natural-scale Lab values for ITA formula
        L_nat, a_nat, b_nat = _lab_to_natural_scale(dominant_lab)

        # ── Write outputs ──────────────────────────────────────────────────────
        ctx.skin.dominant_hex = dominant_hex
        ctx.skin.dominant_rgb = dominant_rgb
        ctx.skin.lab_values   = (L_nat, a_nat, b_nat)

        return ctx
