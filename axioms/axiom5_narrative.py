# -*- coding: utf-8 -*-
"""Narrative axiom for constraint layer"""

def validate(data: dict) -> bool:
    if not isinstance(data, dict):
        return False
    if "topic" not in data and "content" not in data:
        return False
    limit = data.get("limit", 280)
    if "content" in data and len(data["content"]) > limit:
        return False
    if "content" in data:
        lines = [l.strip() for l in data["content"].split("\n") if l.strip()]
        if len(lines) < 2:
            return False
    return True

def compute(data: dict, state=None) -> dict:
    content = data.get("content", "")
    lines = [l.strip() for l in content.split("\n") if l.strip()]
    return {
        "hook": lines[0] if lines else "",
        "body": lines[1:-1] if len(lines) > 2 else [],
        "cta": lines[-1] if len(lines) > 1 else "",
        "line_count": len(lines),
        "valid": validate(data),
        "layer": "constraints",
    }

if __name__ == "__main__":
    test = {"topic": "test", "content": "Hook\nBody\nCTA"}
    print("validate:", validate(test))
    print("compute:", compute(test))
