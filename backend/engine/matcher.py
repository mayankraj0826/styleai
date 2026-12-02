"""
engine/matcher.py
-----------------
Rule Matrix lookup engine.
Maps (undertone, body_shape, occasion) to styling rules.
"""

import json
from pathlib import Path
from typing import Dict, Any

_RULE_MATRIX_PATH = Path(__file__).parent / "rule_matrix.json"


class RuleMatcher:
    def __init__(self, rule_matrix_path: Path = _RULE_MATRIX_PATH):
        self.rule_matrix_path = rule_matrix_path
        self._rules = {}
        self._fallback = {}
        self._load_rules()

    def _load_rules(self):
        if not self.rule_matrix_path.exists():
            raise FileNotFoundError(f"Rule matrix not found at {self.rule_matrix_path}")

        with open(self.rule_matrix_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self._rules = data.get("rules", {})
        self._fallback = data.get("fallback_rule", {})

    def match(self, undertone: str, body_shape: str, occasion: str) -> Dict[str, Any]:
        """
        Lookup recommendation rule by (undertone, body_shape, occasion).

        Returns:
            Dict containing palette, silhouettes, fabrics, accessories, styling_tip, lookup_key
        """
        key = f"{undertone}__{body_shape}__{occasion}"

        # 1. Exact Match
        if key in self._rules:
            res = dict(self._rules[key])
            res["lookup_key"] = key
            res["match_type"] = "exact"
            return res

        # 2. Fuzzy / Partial Fallback (Undertone + Occasion, ignore shape)
        for r_key, rule in self._rules.items():
            u, s, o = r_key.split("__")
            if u == undertone and o == occasion:
                res = dict(rule)
                res["lookup_key"] = r_key
                res["match_type"] = "partial_undertone_occasion"
                return res

        # 3. Fuzzy / Partial Fallback (Body Shape + Occasion, ignore undertone)
        for r_key, rule in self._rules.items():
            u, s, o = r_key.split("__")
            if s == body_shape and o == occasion:
                res = dict(rule)
                res["lookup_key"] = r_key
                res["match_type"] = "partial_shape_occasion"
                return res

        # 4. Ultimate Fallback
        res = dict(self._fallback)
        res["lookup_key"] = "fallback"
        res["match_type"] = "fallback"
        return res
