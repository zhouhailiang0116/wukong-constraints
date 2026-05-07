# -*- coding: utf-8 -*-
"""
wukong_constraints/core/tests/test_axioms.py

测试8个公理能够被 AxiomSystem 正确加载，并验证接口完整性。
覆盖：growth, light, color, layout, narrative, boundary, freedom, causal
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from core.axioms import AxiomSystem

AXIOM_NAMES = ['growth', 'light', 'color', 'layout', 'narrative', 'boundary', 'freedom', 'causal']

def test_axiom_system_initializes():
    axioms = AxiomSystem()
    assert os.path.isdir(axioms.axioms_dir)

def test_all_axioms_load():
    """所有8个公理都能被 AxiomSystem 动态加载"""
    axioms = AxiomSystem()
    for name in AXIOM_NAMES:
        mod = axioms.get(name)
        assert mod is not None, f"Axiom {name} failed to load"

def test_axioms_5_through_8_have_validate():
    """公理5-8有validate()接口（公理1-4是旧版函数接口）"""
    axioms = AxiomSystem()
    for name in ['narrative', 'boundary', 'freedom', 'causal']:
        mod = axioms.get(name)
        assert hasattr(mod, 'validate'), f"Axiom {name} missing validate()"

def test_axioms_5_through_8_have_compute():
    """公理5-8有compute()接口（公理1-4是旧版函数接口）"""
    axioms = AxiomSystem()
    for name in ['narrative', 'boundary', 'freedom', 'causal']:
        mod = axioms.get(name)
        assert hasattr(mod, 'compute'), f"Axiom {name} missing compute()"

def test_list_axioms_returns_8():
    """list_axioms() 返回恰好8个公理"""
    axioms = AxiomSystem()
    available = axioms.list_axioms()
    assert len(available) == 8, f"Expected 8 axioms, got {len(available)}"

def test_growth_has_main_function():
    """growth公理（旧版）有main()函数"""
    axioms = AxiomSystem()
    mod = axioms.get('growth')
    assert callable(mod.main), "Axiom growth should have main()"

def test_narrative_compute_basic():
    """narrative compute() 对标准叙事数据返回正确字段"""
    from axioms.axiom5_narrative import compute, validate
    data = {"topic": "test", "content": "Hook\nBody\nCTA"}
    result = compute(data)
    assert isinstance(result, dict)
    assert 'line_count' in result
    assert result['line_count'] >= 2
    assert result['valid'] is True

def test_narrative_validate_rejects_single_line():
    """narrative validate() 拒绝少于2行的内容"""
    from axioms.axiom5_narrative import validate
    data = {"topic": "test", "content": "Only one line"}
    assert validate(data) is False

def test_narrative_validate_rejects_too_long():
    """narrative validate() 拒绝超过280字符的内容"""
    from axioms.axiom5_narrative import validate
    data = {"topic": "test", "content": "x" * 300}
    assert validate(data) is False

def test_boundary_validate_no_overlap():
    """boundary validate() 对无重叠的 MUST/CANNOT 返回 True"""
    from axioms.axiom6_boundary import validate
    data = {"boundaries": [
        {"type": "MUST", "rect": (10, 10, 50, 50)},
        {"type": "CANNOT", "rect": (60, 60, 100, 100)},
    ]}
    assert validate(data) is True

def test_boundary_validate_rejects_overlap():
    """boundary validate() 对有重叠的 MUST/CANNOT 返回 False"""
    from axioms.axiom6_boundary import validate
    data = {"boundaries": [
        {"type": "MUST", "rect": (10, 10, 50, 50)},
        {"type": "CANNOT", "rect": (40, 40, 80, 80)},  # 重叠区域
    ]}
    assert validate(data) is False

def test_boundary_compute_iou():
    """boundary compute_iou() 计算正确"""
    from axioms.axiom6_boundary import compute_iou
    r1 = {"rect": (10, 10, 50, 50)}
    r2 = {"rect": (40, 40, 80, 80)}
    iou = compute_iou(r1, r2)
    assert 0 < iou < 1, f"Expected 0<IoU<1, got {iou}"

def test_freedom_validate_valid_intensity():
    """freedom validate() 接受 intensity 在 [0,1] 范围内"""
    from axioms.axiom7_freedom import validate
    data = {"freedom": {"intensity": 0.7}}
    assert validate(data) is True

def test_freedom_validate_rejects_out_of_range():
    """freedom validate() 拒绝 intensity 超出 [0,1] 范围"""
    from axioms.axiom7_freedom import validate
    data = {"freedom": {"intensity": 1.5}}
    assert validate(data) is False
    data2 = {"freedom": {"intensity": -0.1}}
    assert validate(data2) is False

def test_freedom_compute_returns_freedom_gap():
    """freedom compute() 返回包含 freedom_gap 的 dict"""
    from axioms.axiom7_freedom import compute
    # constraints 期望是 {"must": [...], "cannot": [...], "can": [...]}，不是整数
    data = {"freedom": {"intensity": 0.5}, "constraints": {"must": ["a"], "cannot": ["b"], "can": ["c","d","e"]}}
    result = compute(data)
    assert isinstance(result, dict)
    assert 'freedom_gap' in result
    assert 0 <= result['freedom_gap'] <= 1

def test_causal_compute_returns_pair_count():
    """causal compute() 返回 pair_count"""
    from axioms.axiom8_causal import compute
    data = {"causal_pairs": [
        {"cause": "light", "effect": "color", "law_type": "MUST"},
        {"cause": "growth", "effect": "boundary", "law_type": "CAN"},
    ]}
    result = compute(data)
    assert result['pair_count'] == 2
    assert result['must_count'] == 1
    assert result['can_count'] == 1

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
    print(f"\n{'='*40}")
    print(f"Results: {len([n for n in list(globals().keys()) if n.startswith('test_')])} total")
    if failed:
        print(f"FAILED: {failed}")
        sys.exit(1)
    else:
        print("All passed.")
