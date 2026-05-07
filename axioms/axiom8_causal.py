# -*- coding: utf-8 -*-
"""Causal axiom for constraint layer"""

def validate(data: dict) -> bool:
    return True

def compute(data: dict, state=None) -> dict:
    pairs = data.get("causal_pairs", [])
    must = [p for p in pairs if p.get("law_type") == "MUST"]
    can = [p for p in pairs if p.get("law_type") == "CAN"]
    return {
        "pair_count": len(pairs),
        "must_count": len(must),
        "can_count": len(can),
        "valid": True,
        "layer": "constraints",
    }

if __name__ == "__main__":
    test = {"causal_pairs": [
        {"cause": "light", "effect": "color", "correlation": 0.82, "law_type": "MUST"}
    ]}
    print("validate:", validate(test))
    print("compute:", compute(test))
