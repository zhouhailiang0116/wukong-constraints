# -*- coding: utf-8 -*-
"""Freedom axiom for constraint layer"""

def validate(data: dict) -> bool:
    if "freedom" not in data:
        return True
    freedom = data["freedom"]
    if "intensity" in freedom:
        intensity = freedom["intensity"]
        if not (0 <= intensity <= 1):
            return False
    if "override_mask" in freedom:
        mask = freedom["override_mask"]
        if not isinstance(mask, list):
            return False
        if not all(isinstance(m, bool) for m in mask):
            return False
    return True

def compute_freedom_gap(must: int, cannot: int, can: int) -> float:
    total = must + cannot + can
    return can / total if total > 0 else 1.0

def compute(data: dict, state=None) -> dict:
    freedom = data.get("freedom", {})
    constraints = data.get("constraints", {})
    intensity = freedom.get("intensity", 0.5)
    m = len(constraints.get("must", []))
    cn = len(constraints.get("cannot", []))
    ca = len(constraints.get("can", []))
    return {
        "intensity": intensity,
        "freedom_gap": compute_freedom_gap(m, cn, ca),
        "valid": validate(data),
        "layer": "constraints",
    }

if __name__ == "__main__":
    test = {"freedom": {"intensity": 0.7}}
    print("validate:", validate(test))
    print("compute:", compute(test))
