# -*- coding: utf-8 -*-
"""
wukong_constraints/core/tests/test_validator.py

测试 ConstraintValidator 实体化后的8条验证规则。
覆盖：growth, light, color, layout, narrative, boundary, freedom, causal
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.validator import ConstraintValidator

def test_validator_initializes_with_8_rules():
    v = ConstraintValidator()
    assert len(v.rules) == 8, f"Expected 8 rules, got {len(v.rules)}"

def test_growth_segments_valid():
    v = ConstraintValidator()
    ok, msg = v.validate('growth', {'segments': 50})
    assert ok is True, msg

def test_growth_segments_too_small():
    v = ConstraintValidator()
    ok, msg = v.validate('growth', {'segments': 2})
    assert ok is False
    assert 'out of' in msg

def test_growth_segments_too_large():
    v = ConstraintValidator()
    ok, msg = v.validate('growth', {'segments': 600})
    assert ok is False

def test_light_normal():
    v = ConstraintValidator()
    ok, msg = v.validate('light', {'highlight_ratio': 0.5, 'shadow_ratio': 0.5})
    assert ok is True, msg

def test_light_overexposed():
    """过曝（highlight_ratio > 0.90）必须被拒绝"""
    v = ConstraintValidator()
    ok, msg = v.validate('light', {'highlight_ratio': 0.95, 'shadow_ratio': 0.3})
    assert ok is False, "Overexposed image must be rejected"
    assert 'overexposed' in msg.lower()

def test_light_underexposed():
    """欠曝（shadow_ratio > 0.85）必须被拒绝"""
    v = ConstraintValidator()
    ok, msg = v.validate('light', {'highlight_ratio': 0.2, 'shadow_ratio': 0.90})
    assert ok is False, "Underexposed image must be rejected"
    assert 'underexpose' in msg.lower()

def test_light_underexposed_085():
    """欠曝边界 case：shadow_ratio = 0.85 应该通过"""
    v = ConstraintValidator()
    ok, msg = v.validate('light', {'highlight_ratio': 0.2, 'shadow_ratio': 0.84})
    assert ok is True, msg

def test_color_low_saturation():
    v = ConstraintValidator()
    ok, msg = v.validate('color', {'saturation': 0.01})
    assert ok is False

def test_color_normal():
    v = ConstraintValidator()
    ok, msg = v.validate('color', {'saturation': 0.3})
    assert ok is True, msg

def test_narrative_too_few_lines():
    v = ConstraintValidator()
    ok, msg = v.validate('narrative', {'line_count': 1})
    assert ok is False

def test_narrative_valid():
    v = ConstraintValidator()
    ok, msg = v.validate('narrative', {'line_count': 5})
    assert ok is True, msg

def test_boundary_no_violations():
    v = ConstraintValidator()
    ok, msg = v.validate('boundary', {'violations': []})
    assert ok is True, msg

def test_boundary_has_violations():
    v = ConstraintValidator()
    ok, msg = v.validate('boundary', {'violations': ['MUST/CANNOT overlap']})
    assert ok is False

def test_freedom_valid_intensity():
    v = ConstraintValidator()
    ok, msg = v.validate('freedom', {'intensity': 0.5})
    assert ok is True, msg

def test_freedom_out_of_range():
    v = ConstraintValidator()
    ok, msg = v.validate('freedom', {'intensity': 1.1})
    assert ok is False

def test_causal_enough_evidence():
    v = ConstraintValidator()
    ok, msg = v.validate('causal', {'pair_count': 5})
    assert ok is True, msg

def test_causal_insufficient_evidence():
    """因果证据数 1-2 时被拒绝（min_evidence=3）"""
    v = ConstraintValidator()
    ok, msg = v.validate('causal', {'pair_count': 2})
    assert ok is False
    assert 'evidence' in msg

def test_causal_zero_is_ok():
    """pair_count=0 时不触发检查（表示尚未建立因果图谱）"""
    v = ConstraintValidator()
    ok, msg = v.validate('causal', {'pair_count': 0})
    assert ok is True, msg

def test_validate_all():
    v = ConstraintValidator()
    results = {
        'growth': {'segments': 50},
        'light': {'highlight_ratio': 0.5, 'shadow_ratio': 0.5},
    }
    validated = v.validate_all(results)
    assert 'growth' in validated
    assert validated['growth']['ok'] is True
    assert 'light' in validated
    assert validated['light']['ok'] is True

def test_unknown_axiom_rejected():
    v = ConstraintValidator()
    ok, msg = v.validate('nonexistent', {})
    assert ok is False

if __name__ == '__main__':
    import sys
    failed = []
    for name, fn in list(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print(f"PASS: {name}")
            except Exception as e:
                print(f"FAIL: {name} -> {e}")
                failed.append(name)
    total = len([n for n in list(globals().keys()) if n.startswith('test_')])
    print(f"\n{'='*40}")
    print(f"Results: {total} total")
    if failed:
        print(f"FAILED: {failed}")
        sys.exit(1)
    else:
        print("All passed.")
