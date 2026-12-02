"""
tests/test_api_endpoints.py — Pytest suite for FastAPI endpoints & Rule Engine
"""

import pytest
import pytest_asyncio
import numpy as np
import cv2
from httpx import AsyncClient, ASGITransport
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from main import app
from engine.matcher import RuleMatcher
from engine.budget_filter import match_and_filter_products


@pytest.fixture
def matcher():
    return RuleMatcher()


class TestRuleMatcher:

    def test_exact_lookup(self, matcher):
        res = matcher.match("Warm", "Hourglass", "Wedding")
        assert res["lookup_key"] == "Warm__Hourglass__Wedding"
        assert res["match_type"] == "exact"
        assert "Gold" in res["accessories"]["jewelry_tone"]
        assert len(res["palette"]["primary"]) > 0

    def test_fallback_on_unknown_combination(self, matcher):
        res = matcher.match("UnknownUndertone", "UnknownShape", "UnknownOccasion")
        assert res["match_type"] == "fallback"
        assert "palette" in res

    def test_product_matching_filters_by_budget(self):
        # Budget max 2000 INR
        prods = match_and_filter_products(
            undertone="Warm",
            body_shape="Hourglass",
            occasion="Casual",
            budget_min=0,
            budget_max=2000
        )
        for p in prods:
            assert p["price_inr"] <= 2000
            assert p["match_score"] > 0


@pytest.mark.asyncio
class TestAPIEndpoints:

    async def test_health_check(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            res = await ac.get("/health")
            assert res.status_code == 200
            assert res.json()["status"] == "online"

    async def test_occasions_endpoint(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            res = await ac.get("/api/v1/occasions")
            assert res.status_code == 200
            assert "Wedding" in res.json()["occasions"]

    async def test_analyze_endpoint_invalid_occasion(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            # Synthetic 100x100 image
            img = np.zeros((100, 100, 3), dtype=np.uint8)
            _, img_bytes = cv2.imencode(".jpg", img)

            files = {"image": ("test.jpg", img_bytes.tobytes(), "image/jpeg")}
            data = {"occasion": "InvalidOccasion"}

            res = await ac.post("/api/v1/analyze", files=files, data=data)
            assert res.status_code == 400
            assert "INVALID_OCCASION" in res.json()["detail"]

    async def test_analyze_endpoint_invalid_filetype(self):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            files = {"image": ("test.txt", b"plain text", "text/plain")}
            data = {"occasion": "Casual"}

            res = await ac.post("/api/v1/analyze", files=files, data=data)
            assert res.status_code == 415
            assert "UNSUPPORTED_FORMAT" in res.json()["detail"]
