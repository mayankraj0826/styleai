"""
schemas/analyze.py — Pydantic Request & Response Schemas for POST /api/v1/analyze
"""

from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class RGBColor(BaseModel):
    r: int
    g: int
    b: int


class SkinAnalysisOutput(BaseModel):
    dominant_hex: str
    dominant_rgb: RGBColor
    undertone: str
    undertone_confidence: float
    ita_angle: float
    skin_tone_label: str


class BodyRatios(BaseModel):
    shoulder_to_hip: float
    shoulder_to_waist: float
    hip_to_waist: float


class BodyAnalysisOutput(BaseModel):
    shape: str
    confidence: float
    ratios: BodyRatios
    landmark_visibility: Dict[str, bool] = Field(default_factory=dict)


class PaletteOutput(BaseModel):
    primary: List[str]
    secondary: List[str]
    avoid: List[str]


class SilhouettesOutput(BaseModel):
    recommended: List[str]
    necklines: List[str]
    avoid: List[str]


class AccessoriesOutput(BaseModel):
    jewelry_tone: str
    bag_style: str
    footwear: List[str]


class RecommendationOutput(BaseModel):
    lookup_key: str
    match_type: Optional[str] = "exact"
    palette: PaletteOutput
    silhouettes: SilhouettesOutput
    fabrics: List[str]
    accessories: AccessoriesOutput
    styling_tip: str


class ProductMatchOutput(BaseModel):
    product_id: str
    title: str
    brand: str
    price_inr: float
    original_price_inr: Optional[float] = None
    discount_pct: Optional[float] = None
    color: str
    size_available: List[str]
    image_url: str
    product_url: str
    match_score: float
    match_reasons: List[str]


class AnalyzeResponse(BaseModel):
    request_id: str
    processing_time_ms: float
    status: str
    analysis: Dict[str, Any]
    recommendation: RecommendationOutput
    products: List[ProductMatchOutput]
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    status: str = "error"
    error_code: str
    message: str
    request_id: str
