"""
routers/analyze.py — Primary Analysis Endpoint
------------------------------------------------
POST /api/v1/analyze
Combines Vision Pipeline (Phase 1) + Rule Matcher (Phase 3) + E-Commerce Matching.
"""

import time
import uuid
from typing import Optional
from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from vision.pipeline import run_pipeline, context_to_dict, _to_python_type
from engine.matcher import RuleMatcher
from engine.budget_filter import match_and_filter_products
from schemas.analyze import AnalyzeResponse, ErrorResponse
from database import get_db
from models.models import AnalysisResult

router = APIRouter(prefix="/api/v1", tags=["Analysis"])

# Instantiate rule matcher once
_matcher = RuleMatcher()

ALLOWED_OCCASIONS = {
    "Wedding", "Interview", "Casual", "Party",
    "Formal", "Date", "Travel", "Gym"
}

ALLOWED_MIME_TYPES = {
    "image/jpeg", "image/png", "image/webp", "image/jpg"
}


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_photo(
    image: UploadFile = File(..., description="JPEG/PNG/WebP image file max 10MB"),
    occasion: str = Form("Casual", description="Target occasion (e.g., Wedding, Interview, Casual)"),
    budget_min: float = Form(0, description="Minimum price filter in INR"),
    budget_max: float = Form(99999, description="Maximum price filter in INR"),
    db: AsyncSession = Depends(get_db)
):
    request_id = str(uuid.uuid4())
    t0 = time.perf_counter()

    # 1. Validate inputs
    if occasion not in ALLOWED_OCCASIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"INVALID_OCCASION: Occasion '{occasion}' not allowed. Must be one of {sorted(ALLOWED_OCCASIONS)}"
        )

    if image.content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"UNSUPPORTED_FORMAT: File type '{image.content_type}' not supported. Allowed: JPEG, PNG, WebP."
        )

    image_bytes = await image.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="IMAGE_TOO_LARGE: Uploaded image exceeds 10MB limit."
        )

    # 2. Run Computer Vision Pipeline
    ctx = run_pipeline(image_bytes)

    if ctx.errors:
        err_msg = ctx.errors[0]
        if "NO_FACE_DETECTED" in err_msg:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="NO_FACE_DETECTED: Could not detect a human face in the image. Please upload a clear front-facing photo."
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"PIPELINE_ERROR: {err_msg}"
        )

    ctx_dict = context_to_dict(ctx)
    skin_data = _to_python_type(ctx_dict["skin"])
    body_data = _to_python_type(ctx_dict["body"])

    # 3. Recommendation Rule Engine Match
    raw_rec = _matcher.match(
        undertone=skin_data["undertone"],
        body_shape=body_data["shape"],
        occasion=occasion
    )
    recommendation = _to_python_type(raw_rec)

    # 4. E-Commerce Product Match & Budget Filter
    raw_prods = match_and_filter_products(
        undertone=skin_data["undertone"],
        body_shape=body_data["shape"],
        occasion=occasion,
        budget_min=budget_min,
        budget_max=budget_max
    )
    matched_prods = _to_python_type(raw_prods)

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    # 5. Async Save Result to DB
    try:
        db_result = AnalysisResult(
            id=request_id,
            occasion=occasion,
            skin_analysis=skin_data,
            body_analysis=body_data,
            recommendation=recommendation,
            matched_products=matched_prods
        )
        db.add(db_result)
        await db.commit()
    except Exception as e:
        print(f"[Warning] Failed to save DB record: {e}")

    return {
        "request_id": request_id,
        "processing_time_ms": elapsed_ms,
        "status": "success",
        "analysis": {
            "skin": skin_data,
            "body": body_data
        },
        "recommendation": recommendation,
        "products": matched_prods,
        "errors": [str(e) for e in ctx.errors],
        "warnings": [str(w) for w in ctx.warnings]
    }
