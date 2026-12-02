"""
Step 2 — SkinExtractor
-----------------------
Crops the face ROI from the detected bounding box, converts to YCrCb,
applies a skin-pixel range mask, and morphologically cleans the mask.

Inputs:  context.image_bgr, context.face_bbox
Outputs: context.face_roi_bgr   (cropped face region)
         context.skin_mask       (binary mask over face ROI)
         context.skin_pixels_lab (Nx3 array of skin pixels in CIE Lab)
"""

import cv2
import numpy as np
from vision.context import VisionContext

# ── YCrCb skin pixel range (empirically validated) ───────────────────────────
_CR_MIN, _CR_MAX = 133, 173
_CB_MIN, _CB_MAX = 77, 127

# Morphological kernel for mask cleaning
_KERNEL = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


class SkinExtractor:
    """
    Extracts skin-colored pixels from the face region.

    Pipeline:
      1. Expand the face bounding box slightly (10%) to include neck.
      2. Convert face ROI from BGR → YCrCb.
      3. Apply in-range mask: Cr ∈ [133,173], Cb ∈ [77,127].
      4. Erode then dilate (closing) to remove noise.
      5. Mask the BGR face ROI → extract only skin pixels.
      6. Convert skin pixels BGR → CIE Lab for downstream clustering.
    """

    def __init__(self, bbox_expand_ratio: float = 0.10):
        self.expand = bbox_expand_ratio

    def extract(self, ctx: VisionContext) -> VisionContext:
        if ctx.image_bgr is None:
            ctx.errors.append("SkinExtractor: image_bgr is None.")
            return ctx
        if ctx.face_bbox is None:
            ctx.errors.append("SkinExtractor: face_bbox is None — run FaceDetector first.")
            return ctx

        img_h, img_w = ctx.image_bgr.shape[:2]
        x, y, w, h   = ctx.face_bbox

        # ── 1. Expand bounding box ───────────────────────────────────────────────
        dx = int(w * self.expand)
        dy = int(h * self.expand)
        x1 = max(0, x - dx)
        y1 = max(0, y - dy)
        x2 = min(img_w, x + w + dx)
        y2 = min(img_h, y + h + dy)
        face_roi = ctx.image_bgr[y1:y2, x1:x2].copy()

        if face_roi.size == 0:
            ctx.errors.append("SkinExtractor: empty face ROI after crop.")
            return ctx

        # ── 2. BGR → YCrCb ──────────────────────────────────────────────────────
        ycrcb = cv2.cvtColor(face_roi, cv2.COLOR_BGR2YCrCb)

        # ── 3. Skin range mask ───────────────────────────────────────────────────
        lower = np.array([0,   _CR_MIN, _CB_MIN], dtype=np.uint8)
        upper = np.array([255, _CR_MAX, _CB_MAX], dtype=np.uint8)
        mask  = cv2.inRange(ycrcb, lower, upper)

        # ── 4. Morphological cleanup ─────────────────────────────────────────────
        mask = cv2.erode(mask,  _KERNEL, iterations=1)
        mask = cv2.dilate(mask, _KERNEL, iterations=2)

        # ── 5. Apply mask to BGR face ROI ────────────────────────────────────────
        skin_bgr = cv2.bitwise_and(face_roi, face_roi, mask=mask)

        # ── 6. Extract non-zero skin pixels → convert to CIE Lab ─────────────────
        skin_pixels_bgr = face_roi[mask > 0]          # shape (N, 3)
        if len(skin_pixels_bgr) == 0:
            ctx.warnings.append("SkinExtractor: skin mask empty. Falling back to full face ROI pixels.")
            skin_pixels_bgr = face_roi.reshape(-1, 3)

        if len(skin_pixels_bgr) < 100:
            ctx.warnings.append(
                f"SkinExtractor: only {len(skin_pixels_bgr)} skin pixels found. "
                "Result may be inaccurate. Ensure good lighting and a clear face photo."
            )

        # Reshape to (1, N, 3) for cvtColor, then back to (N, 3)
        # numpy 2.x: ascontiguousarray ensures correct memory layout for cv2
        pixels_reshaped = np.ascontiguousarray(
            skin_pixels_bgr.reshape(1, -1, 3), dtype=np.float32
        ) / 255.0
        lab_reshaped    = cv2.cvtColor(pixels_reshaped, cv2.COLOR_BGR2Lab)
        skin_pixels_lab = np.ascontiguousarray(lab_reshaped.reshape(-1, 3), dtype=np.float32)

        # ── Write outputs ────────────────────────────────────────────────────────
        ctx.face_roi_bgr     = face_roi
        ctx.skin_mask        = mask
        ctx.skin_pixels_lab  = skin_pixels_lab   # (N, 3) in CIE Lab

        return ctx
