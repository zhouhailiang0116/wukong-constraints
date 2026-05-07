# -*- coding: utf-8 -*-
"""Boundary axiom for constraint layer"""

def validate(data: dict) -> bool:
    if "boundaries" not in data:
        return True
    boundaries = data["boundaries"]
    must_regions = [b for b in boundaries if b.get("type") == "MUST"]
    cannot_regions = [b for b in boundaries if b.get("type") == "CANNOT"]
    for must in must_regions:
        for cannot in cannot_regions:
            if _check_overlap(must, cannot):
                return False
    return True

def _check_overlap(region1: dict, region2: dict) -> bool:
    if "rect" not in region1 or "rect" not in region2:
        return False
    r1 = region1["rect"]
    r2 = region2["rect"]
    return not (r1[2] < r2[0] or r1[0] > r2[2] or
                r1[3] < r2[1] or r1[1] > r2[3])

def compute_iou(region1: dict, region2: dict) -> float:
    if "rect" not in region1 or "rect" not in region2:
        return 0.0
    r1, r2 = region1["rect"], region2["rect"]
    ix1 = max(r1[0], r2[0])
    iy1 = max(r1[1], r2[1])
    ix2 = min(r1[2], r2[2])
    iy2 = min(r1[3], r2[3])
    if ix2 < ix1 or iy2 < iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    a1 = (r1[2] - r1[0]) * (r1[3] - r1[1])
    a2 = (r2[2] - r2[0]) * (r2[3] - r2[1])
    union = a1 + a2 - inter
    return inter / union if union > 0 else 0.0

def compute(data: dict, state=None) -> dict:
    boundaries = data.get("boundaries", [])
    must = sum(1 for b in boundaries if b.get("type") == "MUST")
    cannot = sum(1 for b in boundaries if b.get("type") == "CANNOT")
    can = len(boundaries) - must - cannot
    return {
        "must_count": must,
        "cannot_count": cannot,
        "can_count": can,
        "valid": validate(data),
        "layer": "constraints",
    }

if __name__ == "__main__":
    test = {"boundaries": [
        {"type": "MUST", "rect": (10, 10, 50, 50)},
        {"type": "CANNOT", "rect": (60, 60, 100, 100)},
    ]}
    print("validate:", validate(test))
    print("compute:", compute(test))
