"""
main.py — StyleAI FastAPI Application Factory & Server Entry Point
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from config import get_settings
from database import init_db
from routers.analyze import router as analyze_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler — initializes DB tables on startup."""
    print("[STARTUP] StyleAI Backend starting up...")
    await init_db()
    print("[OK] Database initialized.")
    yield
    print("[SHUTDOWN] StyleAI Backend shutting down.")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="StyleAI: AI Fashion & Outfit Styling Assistant API (B.Tech Minor Project)",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# ── CORS Middleware ────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static Uploads Serving ─────────────────────────────────────────────────────
upload_path = Path(settings.upload_dir)
upload_path.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=upload_path), name="uploads")

# ── Include Routers ────────────────────────────────────────────────────────────
app.include_router(analyze_router)


@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "online",
        "app": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env
    }


@app.get("/api/v1/occasions", tags=["Metadata"])
async def list_occasions():
    return {
        "occasions": [
            "Wedding", "Interview", "Casual", "Party",
            "Formal", "Date", "Travel", "Gym"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
