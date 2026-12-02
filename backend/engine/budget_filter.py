"""
engine/budget_filter.py
------------------------
Product match scorer and budget filter.
Ranks products from static_catalog (or scraped data) based on undertone, body shape, occasion, and budget.
"""

import json
from pathlib import Path
from typing import List, Dict, Any

_CATALOG_PATH = Path(__file__).parent.parent / "scraper" / "static_catalog.json"


def match_and_filter_products(
    undertone: str,
    body_shape: str,
    occasion: str,
    budget_min: float = 0,
    budget_max: float = 99999,
    catalog_path: Path = _CATALOG_PATH
) -> List[Dict[str, Any]]:
    """
    Ranks products matching undertone, body shape, and occasion within budget bounds.
    """
    if not catalog_path.exists():
        return []

    with open(catalog_path, "r", encoding="utf-8") as f:
        products = json.load(f)

    results = []
    for prod in products:
        price = prod.get("price_inr", 0)

        # Budget check
        if not (budget_min <= price <= budget_max):
            continue

        # Match score calculation
        score = 0.0
        reasons = []

        if undertone in prod.get("undertone_match", []):
            score += 0.35
            reasons.append("undertone_match")

        if body_shape in prod.get("body_shape_match", []):
            score += 0.35
            reasons.append("silhouette_match")

        if occasion in prod.get("occasion_match", []):
            score += 0.30
            reasons.append("occasion_match")

        if score > 0:
            prod_copy = dict(prod)
            prod_copy["match_score"] = round(score, 2)
            prod_copy["match_reasons"] = reasons
            results.append(prod_copy)

    # Sort descending by match score, then ascending by price
    results.sort(key=lambda p: (-p["match_score"], p["price_inr"]))
    return results
