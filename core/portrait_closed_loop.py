# -*- coding: utf-8 -*-
"""
portrait_closed_loop.py — Portrait 场景完整 E2E 闭环测试

架构：
  perceptual_portrait.render()
      ↓
  AxiomVerifier(arr) → axiom_scores（用内置感知分析）
      ↓
  constraint_solver.solve() + guidance_mapper → solver_params + guidance_params
      ↓
  bridge._fuse_params() → render_params
      ↓
  perceptual_portrait.render(render_params) → 新图
      ↓ (repeat)

作者：八戒 | 2026-04-20 | 悟道体系·Week 3 P2
"""
import sys, os
from pathlib import Path
from typing import Dict, List, Tuple, Any

# ── 路径配置 ──────────────────────────────────────────────────────────────
WUKONG = Path(r"C:\Users\周海亮\.qclaw\workspace\wukong")
EYE_CORE = WUKONG / "wukong_eye" / "core"
CONSTRAINTS_CORE = WUKONG / "wukong_constraints" / "core"
PAINTER_CORE = WUKONG / "wukong_painter" / "core"

for p in (str(CONSTRAINTS_CORE), str(EYE_CORE), str(PAINTER_CORE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np
import cv2
import warnings
warnings.filterwarnings('ignore')

# ── 加载 axiom_verifier（过滤掉模块顶层测试代码）────────────────────────
VERIFIER_PATH = str(EYE_CORE / "axiom_verifier.py")
_verifier_code = open(VERIFIER_PATH, encoding='utf-8').read()
_lines = _verifier_code.split('\n')
# 过滤掉裸 v = AxiomVerifier(...) 在模块顶层（line 11）
_filtered_lines = []
for i, line in enumerate(_lines):
    stripped = line.strip()
    if (stripped.startswith('v = AxiomVerifier')
            and not line.startswith(' ') and not line.startswith('\t')
            and i > 5 and i < 20):
        _filtered_lines.append('# [filtered] ' + line)
    else:
        _filtered_lines.append(line)

vg = {'__name__': 'axiom_verifier', '__file__': VERIFIER_PATH,
      'sys': sys, 'np': np, 'cv2': cv2, '__import__': __import__}
exec('\n'.join(_filtered_lines), vg)
print("[OK] axiom_verifier loaded")

# ── 加载 constraint_solver（已修复 dataclass）─────────────────────────────
CS_PATH = str(CONSTRAINTS_CORE / "constraint_solver.py")
cs_ns = {'__name__': '__main__', '__file__': CS_PATH, 'sys': sys}
cs_ns['np'] = np
exec(open(CS_PATH, encoding='utf-8').read(), cs_ns)
print("[OK] constraint_solver loaded")

# ── 加载 portrait_constraint_bridge（已修复 dataclass）──────────────────
BRIDGE_PATH = str(CONSTRAINTS_CORE / "portrait_constraint_bridge.py")
br_ns = {'__name__': '__main__', '__file__': BRIDGE_PATH, 'sys': sys}
br_ns['np'] = np
exec(open(BRIDGE_PATH, encoding='utf-8').read(), br_ns)
PortraitConstraintBridge = br_ns['PortraitConstraintBridge']
print("[OK] portrait_constraint_bridge loaded")

# ── 加载 perceptual_portrait ─────────────────────────────────────────────
from perceptual_portrait import PerceptualPortrait
print("[OK] perceptual_portrait imported")


# ── 辅助函数 ──────────────────────────────────────────────────────────────

def get_verifier_scores(arr: np.ndarray) -> Dict[str, float]:
    """用 AxiomVerifier 计算感知分数（最准确）"""
    v = vg['AxiomVerifier'](arr)
    scores = v.verify_all()
    # verify_all() returns {axiom: {'score': float, ...}} or {axiom: float}
    cleaned = {}
    for k, val in scores.items():
        if isinstance(val, dict):
            cleaned[k] = val.get('score', val.get('verify_score', 0.0))
        elif isinstance(val, (int, float)):
            cleaned[k] = float(val)
        else:
            cleaned[k] = 0.0
    return cleaned


def render_portrait(size=512, egg_factor=1.2, **kw) -> np.ndarray:
    """渲染 portrait，返回 float32 RGB"""
    pp = PerceptualPortrait(size=(size, size), egg_factor=egg_factor)
    img = pp.render(
        lighting=kw.get('lighting', 'rembrandt'),
        bright=kw.get('bright', 1.2),
        bg_color=kw.get('bg_color', (30, 25, 20)),
        freedom=kw.get('freedom', 0.5),
    )
    return np.array(img).astype(np.float32)


# ── E2E 闭环测试 ──────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("Portrait E2E 闭环测试")
print("=" * 60)

# 初始参数
init_params = {
    'bright': 1.0,
    'lighting': 'rembrandt',
    'bg_color': (30, 25, 20),
    'freedom': 0.3,
    'egg_factor': 1.2,
}

# 初始化 bridge
bridge = PortraitConstraintBridge(verbose=False)

# 渲染初始图
print(f"\n[初始参数] bright={init_params['bright']}, lighting={init_params['lighting']}, freedom={init_params['freedom']}")
arr0 = render_portrait(**init_params)
scores0 = get_verifier_scores(arr0)
score_str = {k.split('_', 1)[1] if k.startswith('verify_') else k: round(float(v), 3)
             for k, v in scores0.items()}
print(f"  初始分数: {score_str}")

# ── 闭环迭代 ──────────────────────────────────────────────────────────────
n_iter = 3
current_params = dict(init_params)
current_arr = arr0

for iteration in range(n_iter):
    print(f"\n--- 迭代 {iteration + 1}/{n_iter} ---")

    # Step 1: 通过 bridge 获取参数建议（提供 arr 让它用 AxiomVerifier）
    bridge_result = bridge.solve(
        axiom_scores=scores0,  # 初始分数（会被 bridge 的 AxiomVerifier 结果覆盖）
        arr=current_arr,
        n_iter=1,
    )

    fused = bridge_result['render_params']
    canNOT = bridge_result['canNOT']
    can_solver = bridge_result['can_solver']

    print(f"  canNOT: {[a['axiom'] if isinstance(a, dict) else a for a in canNOT]}")
    print(f"  can_solver: {[a if isinstance(a, str) else a['axiom'] for a in can_solver]}")
    print(f"  融合参数: {fused}")

    # Step 2: 合并（保留未变的参数）
    for k, v in fused.items():
        if v is not None:
            current_params[k] = v

    # Step 3: 用新参数渲染
    current_arr = render_portrait(**current_params)

    # Step 4: 重新计算分数
    scores_new = get_verifier_scores(current_arr)

    # Step 5: 报告变化
    new_score_str = {k.split('_', 1)[1] if k.startswith('verify_') else k: round(float(v), 3)
                     for k, v in scores_new.items()}
    print(f"  新分数: {new_score_str}")

    total0 = sum(v for v in scores0.values() if isinstance(v, (int, float)))
    total1 = sum(v for v in scores_new.values() if isinstance(v, (int, float)))
    print(f"  total: {total0:.3f} → {total1:.3f} ({total1-total0:+.3f})")

    scores0 = scores_new

# ── 最终总结 ──────────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("最终结果")
print("=" * 60)
final_arr = current_arr
final_scores = scores0
total_final = sum(v for v in final_scores.values() if isinstance(v, (int, float)))
total_init = sum(v for v in get_verifier_scores(arr0).values() if isinstance(v, (int, float)))
print(f"初始 total: {total_init:.3f}")
print(f"最终 total: {total_final:.3f}")
improvement = total_final - total_init
print(f"总提升: {improvement:+.3f} ({improvement/total_init*100:+.1f}%)")
print(f"最终参数: {current_params}")

# 标注几何限制
print(f"\n几何限制（无法改善）: {[a['axiom'] if isinstance(a, dict) else a for a in bridge_result['canNOT']]}")
solvable = [k.split('_', 1)[1] if k.startswith('verify_') else k
            for k, v in final_scores.items()
            if isinstance(v, (int, float)) and v < 0.7]
print(f"待改善: {solvable}")

print("\n=== Portrait E2E 闭环完成 ===")
