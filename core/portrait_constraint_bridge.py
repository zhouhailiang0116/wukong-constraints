# -*- coding: utf-8 -*-
"""
portrait_constraint_bridge.py — constraint_solver → PortraitGuidanceMapper 桥接器

架构定位（Week 3 新版）：
  AxiomVerifier.invert() → constraint_solver → bridge → PortraitGuidanceMapper → PerceptualPortrait

新流程（基于道 的 axiom_verifier.py）：
  portrait.render()
      ↓
  AxiomVerifier.invert(arr, targets, geometric_axioms)
      ├─ compute_axiom_scores()          → 当前感知分数
      ├─ target comparison                → weak_axioms
      ├─ geometric filtering               → canNOT / can_solver
      └─ axiom_math.invert_all(can_solver) → param_constraints
          ↓
  constraint_solver.solve(param_constraints, canNOT)
      └─ rules.apply(param_constraints)   → portrait_params
          ↓
  bridge._fuse_params(solver_params, guidance_params)
      ↓
  render_params

设计原则：
  - AxiomVerifier.invert()：单一入口，完成所有感知分析
  - constraint_solver：只做参数求解，不做感知分析
  - 两路融合：solver（数学精确）+ guidance（工程直觉）

作者：八戒 | 2026-04-18 | 悟道体系·Week 3 产出
"""

from __future__ import annotations
from typing import Any, Dict, List, Tuple
import sys as _sys
import os as _os

_WUKONG = r"C:\Users\周海亮\.qclaw\workspace\wukong"
_EYE_CORE = _os.path.join(_WUKONG, "wukong_eye", "core")
_CONSTRAINTS_CORE = _os.path.join(_WUKONG, "wukong_constraints", "core")
_PAINTER_CORE = _os.path.join(_WUKONG, "wukong_painter", "core")

for p in (_CONSTRAINTS_CORE, _EYE_CORE, _PAINTER_CORE):
    if p not in _sys.path:
        _sys.path.insert(0, p)

if _WUKONG in _sys.path:
    _idx = _sys.path.index(_WUKONG)
    _sys.path.insert(_idx, _CONSTRAINTS_CORE)
    # 去除重复的 _CONSTRAINTS_CORE（在 _idx 之后）
    _remaining = _sys.path[_idx + 1:]
    _first_occurrence = True
    _new_remaining = []
    for p in _remaining:
        if p == _CONSTRAINTS_CORE and not _first_occurrence:
            continue
        if p == _CONSTRAINTS_CORE:
            _first_occurrence = False
        _new_remaining.append(p)
    _sys.path[_idx + 1:] = _new_remaining

import numpy as np

# axiom_math（道产出）
try:
    from axiom_math import invert_all, AXIOM_BY_NAME
    _AXIOM_MATH_OK = True
except ImportError:
    _AXIOM_MATH_OK = False

# constraint_solver（八戒产出）
try:
    from constraint_solver import PortraitConstraintSolver, PortraitConstraintRules
    _SOLVER_OK = True
except ImportError:
    _SOLVER_OK = False


# ═══════════════════════════════════════════════════════════
# 参数映射
# ═══════════════════════════════════════════════════════════

class RenderParam:
    """渲染参数，带方向来源标记"""
    def __init__(self, value: Any, source: str, reason: str, priority: float = 0.5):
        self.value = value
        self.source = source
        self.reason = reason
        self.priority = priority


class PortraitConstraintBridge:
    """
    悟道闭环桥接器（Week 3 新版）

    单一入口：AxiomVerifier.invert()
    单一出口：render_params
    """

    LIGHTING_MAP = {
        'rembrandt': 0, 'split': 1, 'loop': 2, 'butterfly': 3,
        0: 'rembrandt', 1: 'split', 2: 'loop', 3: 'butterfly',
    }
    BG_DECODE = {
        0: (15, 12, 10), 1: (20, 18, 16),
        2: (30, 25, 20), 3: (40, 35, 30),
    }

    BRIGHT_FUSION_FACTOR = 0.6
    FREEDOM_FUSION_FACTOR = 0.7

    # portrait 专用 targets（来自 Week 3 实测）
    DEFAULT_TARGETS = {
        'light':     0.87,   # rembrandt 最优
        'growth':    0.09,   # portrait growth 上限约 0.09
        'color':     0.85,
        'layout':    0.85,
        'narrative': 0.12,  # portrait narrative 上限约 0.12
        'boundary':  0.25,
        'freedom':   0.20,
        'causal':    0.25,
    }

    # portrait 几何约束 axiom（椭圆几何决定，无法通过参数改善）
    GEOMETRIC_AXIOMS = ['growth', 'narrative']

    def __init__(self, verbose: bool = False):
        self.verbose = verbose
        self.solver = PortraitConstraintSolver(verbose=verbose) if _SOLVER_OK else None
        self.rules = PortraitConstraintRules() if _SOLVER_OK else None
        self._mapper = None

    @property
    def mapper(self):
        if self._mapper is None:
            from portrait_guidance_mapper import PortraitGuidanceMapper
            self._mapper = PortraitGuidanceMapper()
        return self._mapper

    # ─────────────────────────────────────────────────────
    # Step 0: AxiomVerifier.invert() — 核心统一入口
    # ─────────────────────────────────────────────────────

    def _solve_from_verifier(
        self,
        portrait_arr: np.ndarray,
        targets: Dict[str, float] = None,
        geometric_axioms: List[str] = None,
    ) -> Dict[str, Any]:
        """
        直接调用 AxiomVerifier.invert() 完成所有感知分析

        这是悟道闭环的"感知→分析"一步：

        Args:
            portrait_arr: portrait 渲染图（np.ndarray）
            targets: 目标 axiom 分数（默认用 DEFAULT_TARGETS）
            geometric_axioms: 几何约束 axiom（默认用 GEOMETRIC_AXIOMS）

        Returns:
            AxiomVerifier.invert() 的完整结果：
            {
                'axiom_scores':      {axiom: score},
                'weak_axioms':       [axiom],
                'geometric_axioms':  [axiom],   # 几何约束
                'canNOT':           [axiom],   # 弱且几何（不可调）
                'can_solver':       [axiom],   # 弱但可调
                'param_constraints': {axiom: {param: (lo, hi)}},
            }
        """
        try:
            from axiom_verifier import AxiomVerifier
            v = AxiomVerifier(portrait_arr)
            result = v.invert(
                targets=targets or self.DEFAULT_TARGETS,
                geometric_axioms=geometric_axioms or self.GEOMETRIC_AXIOMS,
            )

            # 修复：AxiomVerifier.compute() 返回的是 feature 值（如 light=0.0），
            # 不是 axiom score（0~1）。用 PortraitGuidanceMapper 的正确分数替换。
            real_scores = self.mapper._compute_axiom_scores(portrait_arr)
            real_stripped = {}
            for k, v in real_scores.items():
                if k.startswith('verify_'):
                    real_stripped[k[len('verify_'):]] = float(v)
                else:
                    real_stripped[k] = float(v)

            # 用真实分数替换 compute() 的错误值（只替换存在的 key）
            for k in list(result['axiom_scores'].keys()):
                if k in real_stripped:
                    result['axiom_scores'][k] = real_stripped[k]

            # 重新计算 weak/can_solver/canNOT（2026-04-20 修复根因）
            # DEFAULT_TARGETS 中 growth=0.09/narrative=0.12 是 portrait 上限（ceiling），
            # 不是目标下限（floor）。弱公理判断逻辑：
            #   - 非几何公理：score < 0.5 → 弱（可用渲染参数补偿）
            #   - 几何公理：若 target 等于 DEFAULT_TARGETS 默认值 → 不可调（canNOT）
            #               若 target 明确指定高于默认值 → 按 0.5 阈值判断
            # 修复前 bug: v < targets[k]*0.9 → growth=0.21<0.081=False（误判为强），
            #             freedom=0.27<0.18=False（误判为强），boundary=0.56<0.225=False（误判为强）
            targets = targets or self.DEFAULT_TARGETS
            geometric = geometric_axioms or self.GEOMETRIC_AXIOMS
            weak = {}
            for k, v in result['axiom_scores'].items():
                if k in geometric:
                    # 几何公理：若 target 是默认 ceiling 值 → 不可调，不算 weak
                    if k in targets and abs(targets[k] - self.DEFAULT_TARGETS.get(k, 0)) < 0.01:
                        continue  # 跳过，等同于 constraint_solver._compute_weak 的几何排除
                else:
                    # 非几何公理：score < 0.5 → 弱
                    if float(v) >= 0.5:
                        continue
                weak[k] = float(v)
            result['weak_axioms'] = list(weak.keys())
            result['geometric_axioms'] = geometric
            result['canNOT'] = [a for a in geometric if a in weak]
            result['can_solver'] = [a for a in weak if a not in geometric]

            if self.verbose:
                print(f"  [verifier] axiom_scores: {{{', '.join(f'{k}: {v:.3f}' for k, v in result['axiom_scores'].items())}}}")
                print(f"  [verifier] weak: {result['weak_axioms']}")
                print(f"  [verifier] can_solver: {result['can_solver']}")
            return result
        except ImportError as e:
            if self.verbose:
                print(f"  [verifier] AxiomVerifier 不可用: {e}")
            # 回退到简单分数分析（2026-04-20：同步修复，与上方逻辑一致）
            axiom_scores = self.mapper._compute_axiom_scores(portrait_arr)
            stripped = self._strip_verify_prefix(axiom_scores)
            # 弱公理：score < 0.5，几何公理在 DEFAULT_TARGETS 默认值时排除（ceiling 而非 floor）
            weak = {}
            for k, v in stripped.items():
                if k in self.GEOMETRIC_AXIOMS:
                    if abs(self.DEFAULT_TARGETS.get(k, 0) - self.DEFAULT_TARGETS.get(k, 0)) < 0.01:
                        continue  # 默认 ceiling，几何不可调
                else:
                    if float(v) >= 0.5:
                        continue
                weak[k] = float(v)
            return {
                'axiom_scores': stripped,
                'weak_axioms': list(weak.keys()),
                'geometric_axioms': [a for a in self.GEOMETRIC_AXIOMS if a in weak],
                'canNOT': [a for a in self.GEOMETRIC_AXIOMS if a in weak],
                'can_solver': [a for a in weak if a not in self.GEOMETRIC_AXIOMS],
                'param_constraints': {},
            }

    # ─────────────────────────────────────────────────────
    # Step 1: constraint_solver（简化版 — 只做参数求解）
    # ─────────────────────────────────────────────────────

    def _solve_from_solver(
        self,
        param_constraints: Dict[str, Dict],
        canNOT: List[str],
        axiom_scores: Dict[str, float],
    ) -> Tuple[Dict[str, Any], List[Dict]]:
        """
        简化版 solver 调用：直接用 pre-computed param_constraints

        Args:
            param_constraints: {axiom: {param: (lo, hi)}} — 来自 AxiomVerifier.invert()
            canNOT: [axiom] — 几何约束列表
            axiom_scores: {axiom: score} — 当前感知分数（无前缀）
        """
        if not _SOLVER_OK or self.solver is None:
            return self._default_params(), [{'axiom': a} for a in canNOT]

        try:
            # 直接调用 solver 的规则层（跳过 invert_all 和 weak 检测）
            iter_result = self.solver.rules.apply(axiom_invert=param_constraints, axiom_scores=axiom_scores)
            # DEBUG: 检查 axiom_scores 中的 light 值
            _debug_ls = axiom_scores.get('light', 'MISSING')
            if _debug_ls != 'MISSING':
                _debug_ls = float(_debug_ls)
            if self.verbose and 'light' in axiom_scores:
                print(f"  [DEBUG axiom_scores] light={_debug_ls} type={type(_debug_ls)}")

            # 注入 canNOT（几何约束）
            for axiom in canNOT:
                if not any(a['axiom'] == axiom for a in iter_result['canNOT_actions']):
                    iter_result['canNOT_actions'].append({
                        'axiom': axiom,
                        'reason': '几何约束（AxiomVerifier.invert 识别）',
                        'cannot_solve_by': 'bright/freedom/lighting',
                        'requires': '几何升级',
                    })

            params = dict(iter_result['portrait_params'])
            solver_canNOT = iter_result['canNOT_actions']

            if self.verbose:
                print(f"  [solver] params={params}")
                if solver_canNOT:
                    print(f"  [solver] CANNOT: {[a['axiom'] for a in solver_canNOT]}")

            params = self._decode_params(params)
            return params, solver_canNOT

        except Exception as e:
            if self.verbose:
                print(f"  [solver] 失败: {e}")
            return self._default_params(), [{'axiom': a} for a in canNOT]

    # ─────────────────────────────────────────────────────
    # Step 2: PortraitGuidanceMapper（经验驱动）
    # ─────────────────────────────────────────────────────

    def _solve_from_mapper(
        self,
        axiom_scores: Dict[str, float],
    ) -> Tuple[Dict[str, Any], List[str]]:
        """用 PortraitGuidanceMapper 求参数（经验驱动）"""
        try:
            result = self.mapper.get_param_adjustment(axiom_scores)
            params = dict(result.get('suggested_params', {}))
            warnings = result.get('domain_warnings', [])

            if self.verbose:
                print(f"  [guidance] params={params}")
                if warnings:
                    print(f"  [guidance] warnings={warnings}")

            return params, warnings
        except Exception as e:
            if self.verbose:
                print(f"  [guidance] 失败: {e}")
            return self._default_params(), []

    # ─────────────────────────────────────────────────────
    # Step 3: 融合
    # ─────────────────────────────────────────────────────

    def _fuse_params(
        self,
        solver_params: Dict[str, Any],
        guidance_params: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], List[Dict]]:
        """融合 solver（数学）和 guidance（经验）两路建议"""
        fused = {}
        fusion_log = []

        for key in ['bright', 'freedom', 'lighting', 'egg_factor']:
            sv = solver_params.get(key)
            gv = guidance_params.get(key)

            # [Portrait保底] lighting 强制 rembrandt（2026-04-20）
            # rembrandt 的 face contrast 最高(0.251)，portrait 场景光照固定为 rembrandt
            if key == 'lighting':
                fused[key] = 'rembrandt'
                fusion_log.append('lighting=rembrandt（Portrait保底）')
                continue

            if sv is None and gv is None:
                fused[key] = self._default_params().get(key)
                fusion_log.append(f'{key}=default（两路均无建议）')

            elif sv is None:
                fused[key] = gv
                fusion_log.append(f'{key}={gv}（仅guidance）')

            elif gv is None:
                fused[key] = sv
                fusion_log.append(f'{key}={sv}（仅solver）')

            else:
                if key == 'bright' and isinstance(sv, (int, float)) and isinstance(gv, (int, float)):
                    fused[key] = round(
                        sv * self.BRIGHT_FUSION_FACTOR +
                        gv * (1 - self.BRIGHT_FUSION_FACTOR), 3
                    )
                    fusion_log.append(
                        f'{key}: {sv}×{self.BRIGHT_FUSION_FACTOR} + {gv}×{1-self.BRIGHT_FUSION_FACTOR} = {fused[key]}'
                    )
                elif key == 'freedom' and isinstance(sv, (int, float)) and isinstance(gv, (int, float)):
                    fused[key] = round(
                        sv * self.FREEDOM_FUSION_FACTOR +
                        gv * (1 - self.FREEDOM_FUSION_FACTOR), 3
                    )
                    fusion_log.append(
                        f'{key}: {sv}×{self.FREEDOM_FUSION_FACTOR} + {gv}×{1-self.FREEDOM_FUSION_FACTOR} = {fused[key]}'
                    )
                else:
                    fused[key] = sv
                    fusion_log.append(f'{key}={sv}（solver优先）')

        # bg_color
        if 'bg_color' in solver_params and solver_params['bg_color'] is not None:
            fused['bg_color'] = solver_params['bg_color']
            fusion_log.append(f'bg_color={solver_params["bg_color"]}（solver）')
        elif 'bg_color' in guidance_params:
            fused['bg_color'] = guidance_params['bg_color']
            fusion_log.append(f'bg_color={guidance_params["bg_color"]}（guidance）')
        else:
            fused['bg_color'] = (30, 25, 20)
            fusion_log.append('bg_color=(30,25,20)（default）')

        if self.verbose:
            for log in fusion_log:
                print(f"  [fuse] {log}")

        return fused, fusion_log

    # ─────────────────────────────────────────────────────
    # 主入口：solve()
    # ─────────────────────────────────────────────────────

    def solve(
        self,
        axiom_scores: Dict[str, float],
        portrait=None,
        arr: np.ndarray = None,
        target_scores: Dict[str, float] = None,
        n_iter: int = 3,
    ) -> Dict[str, Any]:
        """
        全闭环求解（新版本）：axiom_scores → AxiomVerifier.invert() → 参数融合

        Args:
            axiom_scores: {'verify_light': 0.822, ...} — 当前 axiom 分数
            portrait: PerceptualPortrait 实例（用于 render+verify 迭代）
            arr: portrait 渲染图的 np.ndarray（可选，提供则直接用 AxiomVerifier 分析）
            target_scores: 目标分数（默认用 DEFAULT_TARGETS）
            n_iter: 迭代轮数

        Returns:
            {
                'render_params': {...},           # 最终渲染参数
                'verifier_result': {...},          # AxiomVerifier.invert() 完整输出
                'constraint_params': {...},        # solver 输出
                'guidance_params': {...},         # guidance 输出
                'canNOT': [...],                  # 几何约束 axiom
                'can_solver': [...],              # 可调 axiom
                'fusion_log': [...],              # 融合决策
                'iteration_history': [...],        # 每轮分数变化
            }
        """
        result = {
            'axiom_scores_start': dict(axiom_scores),
            'verifier_result': {},
            'constraint_params': {},
            'guidance_params': {},
            'render_params': {},
            'canNOT': [],
            'can_solver': [],
            'fusion_log': [],
            'iteration_history': [],
        }

        current_scores = dict(axiom_scores)

        for iteration in range(n_iter):
            if self.verbose:
                print(f"\n=== Bridge 迭代 {iteration+1}/{n_iter} ===")
                print(f"当前分数: {{{', '.join(f'{k}: {v:.3f}' for k, v in current_scores.items())}}}")

            # Step 0: AxiomVerifier.invert()
            if portrait is not None or arr is not None:
                if arr is not None:
                    veri_result = self._solve_from_verifier(
                        arr,
                        targets=target_scores,
                        geometric_axioms=self.GEOMETRIC_AXIOMS,
                    )
                    current_scores = veri_result['axiom_scores']
                else:
                    # 用当前分数渲染 portrait 获取 arr
                    render_kw = {k: v for k, v in current_scores.items()
                                 if k in ('lighting', 'bright', 'bg_color', 'freedom')}
                    # 只取 render 参数（不是 axiom_scores 的 key）
                    img = portrait.render(lighting=render_kw.get('lighting', 'rembrandt'),
                                         bright=render_kw.get('bright', 1.2),
                                         bg_color=render_kw.get('bg_color', (30, 25, 20)),
                                         freedom=render_kw.get('freedom', 0.5))
                    arr_iter = np.array(img).astype(np.float32)
                    veri_result = self._solve_from_verifier(
                        arr_iter,
                        targets=target_scores,
                        geometric_axioms=self.GEOMETRIC_AXIOMS,
                    )
                    current_scores = veri_result['axiom_scores']
                    arr = arr_iter
            else:
                veri_result = None

            # Step 1: solver（简化版 — 直接用 pre-computed param_constraints）
            if veri_result is not None:
                param_constraints = veri_result['param_constraints']
                canNOT = veri_result['canNOT']
                can_solver = veri_result['can_solver']
            else:
                stripped = self._strip_verify_prefix(current_scores)
                weak = {k: v for k, v in stripped.items()
                        if k in self.DEFAULT_TARGETS and v < self.DEFAULT_TARGETS[k] * 0.9}
                canNOT = [a for a in self.GEOMETRIC_AXIOMS if a in weak]
                can_solver = [a for a in weak if a not in self.GEOMETRIC_AXIOMS]
                try:
                    from axiom_math import invert_all
                    param_constraints = invert_all(weak) if _AXIOM_MATH_OK else {}
                except:
                    param_constraints = {}

            solver_params, solver_canNOT = self._solve_from_solver(
                param_constraints, canNOT, current_scores
            )

            # Step 2: guidance mapper
            guidance_scores = {
                ('verify_' + k): v for k, v in current_scores.items()
            }
            guidance_params, guidance_warnings = self._solve_from_mapper(guidance_scores)

            # Step 3: 融合
            fused, fusion_log = self._fuse_params(solver_params, guidance_params)

            # 记录
            result['verifier_result'] = veri_result or {}
            result['constraint_params'] = solver_params
            result['guidance_params'] = guidance_params
            result['render_params'] = fused
            result['canNOT'] = solver_canNOT
            result['can_solver'] = can_solver
            result['fusion_log'].extend(fusion_log)
            result['iteration_history'].append({
                'iteration': iteration + 1,
                'params': dict(fused),
                'axiom_scores': dict(current_scores),
                'canNOT': list(solver_canNOT),
                'can_solver': can_solver,
                'fusion_log': list(fusion_log),
            })

            if portrait is None or iteration >= n_iter - 1:
                break

            # 渲染 + 验证（后续迭代）
            render_kw = {k: v for k, v in fused.items()
                         if k in ('lighting', 'bright', 'bg_color', 'freedom')}
            img = portrait.render(**render_kw)
            arr = np.array(img).astype(np.float32)

            # 检查收敛（比较本轮 vs 上轮的 weak 数量）
            veri2 = self._solve_from_verifier(
                arr, targets=target_scores, geometric_axioms=self.GEOMETRIC_AXIOMS,
            )
            verify_scores = veri2['axiom_scores']

            weak_now = veri2['weak_axioms']
            improved = len(weak_now) < len(canNOT) if veri_result else False

            if not improved:
                if self.verbose:
                    print(f"收敛（迭代{iteration+1}）")
                break

            current_scores = verify_scores
            arr = arr  # 保持引用

        # 最终参数
        result['render_params'] = {
            k: v for k, v in fused.items()
            if k in ('bright', 'freedom', 'lighting', 'bg_color')
        }

        return result

    # ─────────────────────────────────────────────────────
    # 工具方法
    # ─────────────────────────────────────────────────────

    def _strip_verify_prefix(self, scores: Dict[str, float]) -> Dict[str, float]:
        """剥离 verify_ 前缀"""
        out = {}
        for k, v in scores.items():
            if k.startswith('verify_'):
                out[k[len('verify_'):]] = float(v)
            else:
                out[k] = float(v)
        return out

    def _default_params(self) -> Dict[str, Any]:
        return {
            'bright':    1.20,
            'freedom':   0.50,
            'lighting':  'rembrandt',
            'bg_color':  (30, 25, 20),
            'egg_factor': 1.20,
        }

    def _decode_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """解码枚举参数"""
        out = dict(params)
        lit = out.get('lighting')
        if isinstance(lit, int):
            out['lighting'] = self.LIGHTING_MAP.get(lit, 'rembrandt')
        elif lit is not None and lit not in ('rembrandt', 'split', 'loop', 'butterfly'):
            out['lighting'] = 'rembrandt'

        bg = out.get('bg_color')
        if isinstance(bg, int):
            out['bg_color'] = self.BG_DECODE.get(bg, (30, 25, 20))
        elif isinstance(bg, (list, tuple)) and len(bg) == 3:
            out['bg_color'] = tuple(bg)

        return out


# ═══════════════════════════════════════════════════════════
# 离线诊断（不依赖 PerceptualPortrait）
# ═══════════════════════════════════════════════════════════

def diagnose_without_portrait(axiom_scores: Dict[str, float]) -> Dict[str, Any]:
    """
    不依赖 portrait 的离线诊断

    用法：
        result = diagnose_without_portrait({
            'verify_light': 0.822, 'verify_growth': 0.070, ...
        })
    """
    bridge = PortraitConstraintBridge(verbose=True)

    # Step 0: 从 axiom_scores 构建 verifier 结果
    stripped = {}
    for k, v in axiom_scores.items():
        if k.startswith('verify_'):
            stripped[k[len('verify_'):]] = float(v)
        else:
            stripped[k] = float(v)

    targets = bridge.DEFAULT_TARGETS
    geometric = bridge.GEOMETRIC_AXIOMS
    weak = {k: v for k, v in stripped.items()
            if k in targets and v < targets[k] * 0.9}
    canNOT = [a for a in geometric if a in weak]
    can_solver = [a for a in weak if a not in geometric]

    try:
        from axiom_math import invert_all
        # invert_all() 期望 {axiom_name: score} 字典
        # 只对 can_solver 中的 axiom 调用 invert_all（几何 axiom 不应被 invert）
        # 避免：growth=0.070 的 invert 结果错误影响 light 的 direction_diff 估计
        can_solver_weak = {k: v for k, v in weak.items() if k in can_solver}
        param_constraints = invert_all(can_solver_weak) if _AXIOM_MATH_OK else {}
    except:
        param_constraints = {}

    # Step 1: solver
    solver_params, solver_canNOT = bridge._solve_from_solver(
        param_constraints, canNOT, stripped
    )

    # Step 2: guidance
    guidance_scores = {('verify_' + k if k not in ('causal',) else k): v
                      for k, v in stripped.items()}
    guidance_params, warnings = bridge._solve_from_mapper(guidance_scores)

    # Step 3: fuse
    fused, fusion_log = bridge._fuse_params(solver_params, guidance_params)

    return {
        'axiom_scores': axiom_scores,
        'weak_axioms': list(weak.keys()),
        'geometric_axioms': geometric,
        'canNOT': canNOT,
        'can_solver': can_solver,
        'param_constraints': {k: list(v.keys()) for k, v in param_constraints.items()},
        'constraint_params': solver_params,
        'guidance_params': guidance_params,
        'fused_params': fused,
        'canNOT_solver': [a['axiom'] for a in solver_canNOT],
        'fusion_log': fusion_log,
    }


# ═══════════════════════════════════════════════════════════
# 测试
# ═══════════════════════════════════════════════════════════

def _test_bridge():
    print("=== portrait_constraint_bridge Week 3 新版测试 ===\n")

    # 场景1：R0基准
    print("【场景1】R0基准离线诊断")
    r0 = {
        'verify_light':     0.822,
        'verify_growth':     0.070,
        'verify_color':      0.850,
        'verify_layout':     0.851,
        'verify_narrative':  0.088,
        'verify_boundary':   0.267,
        'verify_freedom':    0.270,
        'verify_causal':     0.250,
    }
    result = diagnose_without_portrait(r0)
    print(f"弱axiom: {result['weak_axioms']}")
    print(f"几何约束: {result['geometric_axioms']}")
    print(f"can_solver: {result['can_solver']}")
    print(f"融合参数: {result['fused_params']}")
    print(f"CANNOT: {result['canNOT_solver']}")
    print(f"融合日志:")
    for log in result['fusion_log']:
        print(f"  {log}")
    print()

    # 场景2：P1-4已调
    print("【场景2】P1-4已调（boundary=0.933）")
    r1 = dict(r0); r1['verify_boundary'] = 0.933; r1['verify_freedom'] = 0.272
    result2 = diagnose_without_portrait(r1)
    print(f"弱axiom: {result2['weak_axioms']}")
    print(f"canNOT: {result2['canNOT']}")
    print(f"融合参数: {result2['fused_params']}")
    print()

    print("=== 测试完成 ===")


if __name__ == '__main__':
    _test_bridge()
