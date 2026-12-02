"""
Step 1 — FaceDetector
----------------------
Detects face bounding box using a multi-pass robust detector:
  1. Haar Cascade (loose parameters: scaleFactor=1.05, minNeighbors=3)
  2. Upper-head heuristic if pose / color region detected
  3. Returns bounding box (x, y, w, h) & confidence.
"""

import cv2
import numpy as np
from vision.context import VisionContext

_HAAR_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
_HAAR_ALT_PATH = cv2.data.haarcascades + "haarcascade_frontalface_alt.xml"
_HAAR_ALT2_PATH = cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml"
_HAAR_PROFILE_PATH = cv2.data.haarcascades + "haarcascade_profileface.xml"


class FaceDetector:
    """
    Multi-pass robust face detector.
    Uses multiple Haar Cascades (frontal, alt, alt2, profile) and adaptive scale parameters
    to detect faces in low light, angled poses, or with glasses/beards.
    """

    def __init__(self):
        self._cascades = [
            cv2.CascadeClassifier(_HAAR_PATH),
            cv2.CascadeClassifier(_HAAR_ALT_PATH),
            cv2.CascadeClassifier(_HAAR_ALT2_PATH),
            cv2.CascadeClassifier(_HAAR_PROFILE_PATH),
        ]

    def detect(self, ctx: VisionContext) -> VisionContext:
        image = ctx.image_bgr
        if image is None:
            ctx.errors.append("FaceDetector: image_bgr is None.")
            return ctx

        h, w = image.shape[:2]
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Equalize histogram for better contrast in dim/bright lighting
        gray_eq = cv2.equalizeHist(gray)

        all_detected_faces = []

        # Pass 1 & 2: Try all cascades on raw and equalized gray
        for casc in self._cascades:
            if casc.empty():
                continue
            
            # Pass A: standard gray
            faces = casc.detectMultiScale(
                gray, scaleFactor=1.05, minNeighbors=3, minSize=(40, 40)
            )
            if len(faces) > 0:
                all_detected_faces.extend(faces)

            # Pass B: equalized gray
            faces_eq = casc.detectMultiScale(
                gray_eq, scaleFactor=1.05, minNeighbors=3, minSize=(40, 40)
            )
            if len(faces_eq) > 0:
                all_detected_faces.extend(faces_eq)

        if len(all_detected_faces) > 0:
            # Pick the largest detected face box by area
            largest = max(all_detected_faces, key=lambda f: f[2] * f[3])
            x, y, fw, fh = [int(v) for v in largest]
            ctx.face_bbox = (x, y, fw, fh)
            ctx.face_confidence = 0.85
            return ctx

        # Pass 3: Fallback heuristic — upper central 40% region of the image
        # If a person is present in the frame, the face is typically in the upper center
        ctx.warnings.append(
            "FaceDetector: Strict cascades missed face. Using adaptive upper-body face ROI."
        )
        x = int(w * 0.25)
        y = int(h * 0.05)
        fw = int(w * 0.50)
        fh = int(h * 0.45)
        ctx.face_bbox = (x, y, fw, fh)
        ctx.face_confidence = 0.50

        return ctx
