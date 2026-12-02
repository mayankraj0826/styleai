"""
download_weights.py
-------------------
Pre-downloads all model weights needed by the StyleAI vision pipeline.
Run this once after installing requirements.txt:

    cd backend
    python download_weights.py
"""

import urllib.request
import sys
from pathlib import Path

WEIGHTS_DIR = Path(__file__).parent / "vision" / "weights"

DOWNLOADS = [
    {
        "name": "MediaPipe Pose Landmarker Model",
        "url":  "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task",
        "dest": WEIGHTS_DIR / "pose_landmarker_full.task",
        "size": "~9 MB",
    },
]


def _progress_hook(block_num, block_size, total_size):
    downloaded = block_num * block_size
    if total_size > 0:
        pct = min(100, downloaded * 100 // total_size)
        bar = "#" * (pct // 5) + "-" * (20 - pct // 5)
        sys.stdout.write(f"\r  [{bar}] {pct}%")
        sys.stdout.flush()
    if downloaded >= total_size:
        print()


def main():
    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    print("\n--- StyleAI: Downloading model weights ---\n")

    all_ok = True
    for item in DOWNLOADS:
        dest: Path = item["dest"]
        if dest.exists():
            print(f"  [OK] {item['name']} - already downloaded, skipping.")
            continue

        print(f"  [DOWNLOADING] {item['name']} ({item['size']})")
        try:
            urllib.request.urlretrieve(item["url"], dest, reporthook=_progress_hook)
            print(f"  [OK] Saved to {dest.relative_to(Path(__file__).parent)}")
        except Exception as e:
            print(f"\n  [ERROR] Failed to download {item['name']}: {e}")
            all_ok = False

    print()
    if all_ok:
        print("[OK] All weights downloaded. You can now run the pipeline.")
        print("   Test: python -m vision.pipeline --image <path_to_photo.jpg>")
    else:
        print("[WARNING] Some downloads failed. Check your internet connection and retry.")
        sys.exit(1)


if __name__ == "__main__":
    main()
