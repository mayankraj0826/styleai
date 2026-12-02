# StyleAI — AI Fashion & Outfit Styling Assistant
### B.Tech 7th Semester CSE Minor Project

---

## Quick Start (For Team Members)

### 1. Setup Backend (Python)
```bash
cd backend
python -m venv venv

# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
# macOS / Linux
# source venv/bin/activate

pip install -r requirements.txt
python download_weights.py
```

### 2. Run Backend Tests & Server
```bash
cd backend

# Run unit & API integration tests
pytest -v

# Start FastAPI server
uvicorn main:app --reload --port 8000 --host 127.0.0.1
# Swagger UI: http://127.0.0.1:8000/docs
```

### 3. Run Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
# App: http://127.0.0.1:5173
```

---

## Project Structure
```
styleai/
├── backend/
│   ├── vision/              # 6-step CV pipeline
│   │   ├── face_detector.py       # Step 1: OpenCV DNN face detection
│   │   ├── skin_extractor.py      # Step 2: YCrCb skin mask
│   │   ├── color_analyzer.py      # Step 3: CIE Lab K-Means
│   │   ├── undertone_classifier.py # Step 4: ITA° formula
│   │   ├── pose_estimator.py      # Step 5: MediaPipe Pose
│   │   ├── body_shape_classifier.py # Step 6: Ratio math
│   │   └── pipeline.py            # Orchestrator
│   ├── engine/              # Recommendation rule matrix
│   ├── routers/             # FastAPI endpoints
│   ├── models/              # SQLAlchemy ORM
│   ├── schemas/             # Pydantic models
│   └── tests/               # Pytest test suite
└── frontend/                # React + Tailwind
```

---

## Vision Pipeline

```
Photo → Face BBox → YCrCb Skin Mask → CIE Lab K-Means
      → ITA° Undertone → MediaPipe Pose → Ratio Math → Body Shape
```

**Output (JSON):**
```json
{
  "skin": {
    "dominant_hex": "#C49A6C",
    "undertone": "Warm",
    "ita_angle": 34.7
  },
  "body": {
    "shape": "Hourglass",
    "ratios": { "shoulder_to_hip": 1.00, "hip_to_waist": 1.32 }
  }
}
```

---

## Tech Stack
| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Uvicorn |
| CV | OpenCV, MediaPipe Tasks (`PoseLandmarker`) |
| ML | Scikit-Learn K-Means (CIE Lab) |
| DB | SQLite via SQLAlchemy (Async) |
| Frontend | React 19, Vite, Tailwind CSS v4 |
| Auth | JWT (python-jose + bcrypt) |
