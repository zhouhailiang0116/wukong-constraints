# -*- coding: utf-8 -*-
"""
constraint_solver.py — 悟道公理约束求解器 v1.0

职责：给定目标 axiom 分数 → 求满足约束的 portrait 渲染参数

架构（两层）：
  Layer 1（道 & axiom_math）：invert_all() → 数学参数区间
  Layer 2（八戒 & 因果图谱）：PortraitConstraintRules → 真实渲染参数

因果图谱来源：R2-R9（event_id 8-19, 2026-04-17）
  R2:  freedom 0.50→0.58 → boundary +249%   （纹理→结构）
  R3:  bright=1.2/bg=(30,25,20) → contrast↑25%
  R4:  SSS暖色 freedom=0.5 → R通道+8levels
  R5:  egg_factor=1.20 → 下巴宽化，眼窝不受影响
  R6:  光照模式 rembrandt/split/loop/butterfly → contrast 0.226~0.251
  R7:  guidance第一轮收敛，growth/narrative弱分=几何问题
  R8:  overlap=9105下巴/眼窝重叠=解剖正确
  R9:  v6语义上色 vs v12几何绑架

与 axiom_math.py 的关系：
  axiom_math.invert_all(score_dict) → 抽象特征区间
  PortraitConstraintRules.apply()    → portrait 参数具体值

用法：
  solver = PortraitConstraintSolver(max_iter=5)
  params = solver.solve(target_scores={'light': 0.87, 'boundary': 0.93, 'freedom': 0.30})
  # params = {'bright': 1.35, 'freedom': 0.70, 'lighting': 'rembrandt', 'bg_color': (30,25,20)}

作者：八戒 | 2026-04-17 | 悟道体系·Week 2 产出（任务A）
"""

from __future__ import annotations
import sys as _sys
import os as _os
from typing import Dict, List, Tuple, Any, Optional

# ── 路径配置 ─────────────────────────────────────────────
_WUKONG = r"C:\Users\周海亮\.qclaw\workspace\wukong"
_EYE_CORE = _os.path.join(_WUKONG, "wukong_eye", "core")
_PAINTER_CORE = _os.path.join(_WUKONG, "wukong_painter", "core")
for p in (_EYE_CORE, _PAINTER_CORE):
    if p not in _sys.path:
        _sys.path.insert(0, p)

import numpy as np

# axiom_math（道产出）
try:
    from axiom_math import (
        apply_all, invert_all,
        LightAxiom, GrowthAxiom, ColorAxiom, LayoutAxiom,
        NarrativeAxiom, BoundaryAxiom, FreedomAxiom, CausalityAxiom,
        ALL_AXIOMS, AXIOM_BY_NAME,
    )
    _AXIOM_MATH_OK = True
except ImportError:
    _AXIOM_MATH_OK = False


# ═══════════════════════════════════════════════════════════
# 悟道三层闭环·冲突仲裁层
# 悟道成年礼：constraint_solver 增加 resolve_conflict() 方法
# 2026-04-18 | 通执行 | 道的行动指南 v1.0 任务一
# ═══════════════════════════════════════════════════════════

# ── 冲突定义 ─────────────────────────────────────────────
# (axiom_a, axiom_b) → {winner_rules, concession_rules, geometry_constraint}
_CONFLICT_RULES: Dict[Tuple[str, str], Dict] = {

    # 冲突一：色彩强调区 ↔ 空间边界
    # 正解：色彩引导视线，边界约束结构，各干各的
    ('color', 'boundary'): {
        'name': '色彩强调区 ↔ 空间边界',
        'rule': '空间边界优先，色彩服从布局',
        'winner': 'boundary',       # 硬约束优先
        'loser': 'color',
        'concession': {
            'color': '降低饱和度上限，或改为透明叠加',
            'boundary': '保持不变',
        },
        'geometry': '高光像素 ∩ 高饱和像素 = ∅',  # 几何验证
        'scene_override': {},  # 所有场景都一样优先级
    },

    # 冲突二：情感色 ↔ 视觉权重
    # 正解：情感色服务「为什么看」，权重色服务「先看什么」
    ('color', 'layout'): {
        'name': '情感色 ↔ 视觉权重',
        'rule': '场景类型决定优先级',
        'winner': 'scene_dependent',  # 由 scene_type 决定
        'loser': 'scene_dependent',
        'scene_rules': {
            'portrait': {'winner': 'layout', 'loser': 'color',
                         'weight': {'layout': 0.60, 'color': 0.40}},
            'manga':    {'winner': 'color',  'loser': 'layout',
                         'weight': {'layout': 0.40, 'color': 0.60}},
            'abstract': {'winner': 'color',  'loser': 'layout',
                         'weight': {'layout': 0.20, 'color': 0.80}},
        },
        'concession': {
            'layout': '保持焦点清晰，情感色退到背景层',
            'color':  '情感色降低饱和度至 0.5-0.7，或退到背景透明叠加',
        },
    },

    # 冲突三：光影体积 ↔ 色彩饱和度
    # 正解：高光在轮廓，高饱和在情绪焦点，天然分离
    ('light', 'color'): {
        'name': '光影体积 ↔ 色彩饱和度',
        'rule': '几何位置天然分离，冲突时以光影为主',
        'winner': 'light',   # 光影是3D体积感，优先级高
        'loser': 'color',
        'concession': {
            'light': '保持不变，高光区域饱和度上限 0.7',
            'color': '高光像素饱和度 > 0.7 → 强制降至 0.7；最高饱和区域明度上限 0.85',
        },
        'geometry': '高光区域 ∩ 最高饱和区域 = ∅（必须几何验证）',
        'scene_override': {},  # 所有场景都一样
    },

    # 冲突三备选（参数顺序反过来）
    ('color', 'light'): {
        'name': '色彩饱和度 ↔ 光影体积',
        'rule': '几何位置天然分离，冲突时以光影为主',
        'winner': 'light',
        'loser': 'color',
        'concession': {
            'light': '保持不变，高光区域饱和度上限 0.7',
            'color': '高光像素饱和度 > 0.7 → 强制降至 0.7；最高饱和区域明度上限 0.85',
        },
        'geometry': '高光区域 ∩ 最高饱和区域 = ∅（必须几何验证）',
        'scene_override': {},
    },

    # ── 新增冲突规则（2026-04-18 A+真实闭环实测补全）────────
    # A+实测发现：growth/boundary/freedom 三弱打架，是 portrait 的典型困境
    # 根因：三者共享上游驱动 edge_density，当 edge_density 低时三者同时崩溃

    # 冲突四：纹理生长 ↔ 空间边界
    # 真实场景：S2/S3 中 growth=0.13/boundary=0.067，两者同时弱
    # 正解：boundary 是硬约束必须守，growth 弱是几何问题非参数问题（CANNOT浪费）
    ('growth', 'boundary'): {
        'name': '纹理生长 ↔ 空间边界',
        'rule': 'boundary守硬约束IoU=0，growth弱是几何限制非参数问题',
        'winner': 'boundary',      # boundary=IoU=0，portrait底线
        'loser': 'growth',
        'concession': {
            'boundary': '保持IoU=0约束',
            'growth': 'growth<0.15 → CANNOT，调参无效，需Mesh五官或Diffusion LoRA',
        },
        'geometry': 'edge_density>阈值才同时满足；低于阈值→boundary优先',
        'scene_override': {},
    },

    # 冲突五：纹理生长 ↔ 色彩自由度
    # 正解：growth由SSS暖色/纹理决定，freedom由饱和度决定，两者共享edge_density上游
    # 真实场景：S1/S2/S3均检测到此冲突
    ('growth', 'freedom'): {
        'name': '纹理生长 ↔ 色彩自由度',
        'rule': 'edge_density是共同上游，饱和度驱动freedom而非growth',
        'winner': 'freedom',      # freedom由饱和度直接驱动，growth由几何决定
        'loser': 'growth',
        'concession': {
            'freedom': '保持saturation_min阈值',
            'growth': 'growth弱→非参数问题，维持当前bright/bg不变',
        },
        'geometry': 'saturation_min驱动freedom，edge_density驱动growth，各走各的路',
        'scene_override': {},
    },

    # 冲突六：光影 ↔ 色彩自由度
    # 真实场景：S1/S2/S3均检测到此冲突（light低分vs freedom低分打架）
    # 正解：light是3D体积感，硬约束；freedom由纹理/饱和度决定，两者资源争夺
    ('light', 'freedom'): {
        'name': '光影体积 ↔ 色彩自由度',
        'rule': 'light是3D体积感核心，freedom由纹理饱和度驱动，不直接竞争',
        'winner': 'light',         # light决定3D体积感，硬约束
        'loser': 'freedom',
        'concession': {
            'light': '保持当前布光模式（rembrandt/split/loop/butterfly）',
            'freedom': 'saturation调低0.1，compensate with bright微调',
        },
        'geometry': 'light由明暗比决定，freedom由纹理模式决定，共享bright参数',
        'scene_override': {},
    },
}


# ═══════════════════════════════════════════════════════════
# LLM 概率直觉层：预定义规则盲区的兜底仲裁
# 悟道成年礼补完：当 _CONFLICT_RULES 不命中时，
# 用大模型的对齐直觉（非规则记忆）做语义判断。
# ═══════════════════════════════════════════════════════════

def _axiom_semantic_description(name: str) -> str:
    """公理 → 人类可读语义描述（给 LLM 看的上下文）"""
    desc = {
        'growth': '生长扩张（火焰蔓延、根系伸展、人物变形）',
        'boundary': '边界清晰（轮廓锐利、空间隔离、几何形状完整）',
        'light': '光影体积（伦勃朗布光、3D体积感、明暗对比）',
        'color': '色彩表达（饱和度、色相、情感色调）',
        'layout': '构图布局（黄金分割、视线引导、负空间）',
        'narrative': '叙事张力（故事性、情绪节奏、高潮低谷）',
        'freedom': '纹理自由（边缘纹理密度、细节丰富度）',
        'causality': '因果链条（事件因果、逻辑连贯）',
    }
    return desc.get(name, name)


def _call_llm_judgment(
    axiom_a: str,
    axiom_b: str,
    scores: Dict[str, float],
    scene_type: str,
) -> Optional[Dict[str, Any]]:
    """
    调用 LLM 做公理冲突的语义仲裁。

    核心假设（大模型概率直觉的来源）：
      LLM 在训练数据中见过大量创作决策案例，
      它的权重隐式编码了"什么情况下哪个公理应该赢"的先验分布。

    当预定义规则覆盖不到时，这是最接近"创作教练判断"的信号。

    Returns:
        {
            'winner': str,
            'loser': str,
            'confidence': float,  # 0.60-0.70，介于规则(0.80+)和盲分(0.50)之间
            'reason': str,         # LLM 的推理过程
            'source': 'llm_intuition',
        }
        None if LLM 不可用（API key缺失 / 网络错误 / SDK缺失）
    """
    import json, os, re

    # MiniMax-M2.7 API key（用户提供的最新 key）
    _M27_KEY = 'sk-cp-tEZfTzRGBdbdQYujAAQ06RLNlvrRa7c6gAX4dI8KDphAdN3ZAbzFvapPTFSlBq2PtBhv-wpKVXJ1PL76OsGe6jxepGLPSHwti51DaxFa6QK31Kmypy6y_nk'

    api_key = (
        os.environ.get('QCLAW_LLM_API_KEY')
        or os.environ.get('OPENAI_API_KEY')
        or os.environ.get('MOONSHOT_API_KEY')
        or _M27_KEY
    )

    score_a = scores.get(axiom_a, 0.5)
    score_b = scores.get(axiom_b, 0.5)
    sem_a = _axiom_semantic_description(axiom_a)
    sem_b = _axiom_semantic_description(axiom_b)

    scene_desc = {
        'portrait': '人像：结构稳定、情感内敛、光影优先',
        'manga': '漫画：色彩强烈、情绪外放、视觉冲击',
        'abstract': '抽象：自由度最大、规则可被打破',
    }.get(scene_type, scene_type)

    prompt = f"""【悟道公理冲突仲裁】

场景类型：{scene_desc}
当前评分：{axiom_a}({sem_a}) = {score_a:.2f}，{axiom_b}({sem_b}) = {score_b:.2f}

两个公理在争夺渲染资源时，哪个应该优先？给出 winner 和 loser，以及置信度（0.60-0.70）和推理理由。

规则：
- boundary（硬约束，几何底线）优先于 growth/color/layout
- light（3D体积感）优先于 freedom
- narrative（叙事张力）在平静/内省场景优先于 growth（扩张）
- layout（构图）在 manga 场景优先于 color
- 不要只看分数：分数只反映"现状"，不反映"应该"

输出 JSON：
{{"winner": "axiom名", "loser": "axiom名", "confidence": 0.65, "reason": "推理过程"}}
"""

    # ── 从思考内容中提取 JSON ─────────────────────────────
    def _extract_json(raw_text: str) -> Optional[Dict]:
        """从思维模型思考内容或普通输出中提取答案 JSON"""
        # 1. 找 JSON 对象
        for m in re.finditer(r'\{[^{}]{10,2000}\}', raw_text):
            try:
                d = json.loads(m.group())
                if 'winner' in d and 'loser' in d:
                    return d
            except json.JSONDecodeError:
                continue
        # 2. 散落字段（narrative vs growth 这类）
        w = re.search(r'winner["\s:]+([a-z_]+)', raw_text, re.I)
        l = re.search(r'loser["\s:]+([a-z_]+)', raw_text, re.I)
        conf = re.search(r'confidence["\s:]+([0-9.]+)', raw_text, re.I)
        if w and l:
            return {
                'winner': w.group(1).strip(),
                'loser': l.group(1).strip(),
                'confidence': float(conf.group(1)) if conf else 0.65,
                'reason': raw_text[-300:].strip(),
            }
        return None

    # ── 调用链：MiniMax-M2.7（思维推理）→ DeepSeek → OpenAI
    # M2.7 需要 max_tokens=1500+（推理过程占大量 tokens）
    for base_url, model, max_tok, use_m27_key in [
        ('https://api.minimax.chat/v1', 'MiniMax-M2.7', 1500, True),
        ('https://api.moonshot.cn/v1', 'moonshot-v1-8k', 300, False),
        ('https://api.deepseek.com/v1', 'deepseek-chat', 300, False),
        ('https://api.openai.com/v1', 'gpt-4o-mini', 300, False),
    ]:
        try:
            import openai
            key = _M27_KEY if use_m27_key else api_key
            client = openai.OpenAI(api_key=key, base_url=base_url, timeout=60.0)
            resp = client.chat.completions.create(
                model=model,
                messages=[{'role': 'user', 'content': prompt}],
                temperature=0.3,
                max_tokens=max_tok,
            )
            raw = resp.choices[0].message.content.strip()
            data = _extract_json(raw)
            if data and data.get('winner'):
                return {
                    'winner': data['winner'],
                    'loser': data['loser'],
                    'confidence': float(data.get('confidence', 0.65)),
                    'reason': data['reason'],
                    'source': 'llm_intuition',
                    'model': model,
                }
        except Exception:
            continue

    return None


def _get_conflict_key(a: str, b: str) -> Optional[Tuple[str, str]]:
    """查找冲突规则（双向查找）"""
    key = (a, b)
    if key in _CONFLICT_RULES:
        return key
    rev = (b, a)
    if rev in _CONFLICT_RULES:
        return rev
    return None


# ═══════════════════════════════════════════════════════════
# Layer 2：Portrait 因果约束规则（八戒产出，R2-R9）
# ═══════════════════════════════════════════════════════════

class PortraitParamRange:
    """Portrait 单个参数的可行区间 + 推荐值"""
    def __init__(self, p_min: float, p_max: float, p_recommended: float,
                 causal_notes: List[str] = None):
        self.p_min = p_min
        self.p_max = p_max
        self.p_recommended = p_recommended
        self.causal_notes = causal_notes if causal_notes is not None else []

    def clamp(self, value: float) -> float:
        return float(np.clip(value, self.p_min, self.p_max))


class PortraitConstraintRules:
    """
    因果约束规则层：R2-R9 因果图谱 → portrait 参数翻译

    关键设计原则（来自 R7 悟道闭环）：
      - growth/narrative 弱分是几何问题，非参数问题
      - constraint_solver 对这两个公理应该给出 CANNOT 或 MUST 说明
      - 不浪费算力调参，而是给出正确的不干预判断

    用法：
      rules = PortraitConstraintRules()
      suggestion = rules.apply(invert_output, axiom_scores)
    """

    def __init__(self):
        # ── Portrait 参数空间定义 ──────────────────────────────
        # 每个 portrait 参数的完整可行区间
        self.PARAM_SPACE = {
            'bright': PortraitParamRange(
                p_min=0.8, p_max=1.5, p_recommended=1.2,
                causal_notes=[
                    'R3: bright=1.2 → face_mean_V=0.660稳定',
                    'R3: bright↑ → contrast↑（通过扩大face/bg差距）',
                ]
            ),
            'freedom': PortraitParamRange(
                p_min=0.0, p_max=1.0, p_recommended=0.5,
                causal_notes=[
                    'R2: freedom 0.50→0.58 → boundary +249% (0.267→0.933)',
                    'R2: growth/narrative不受freedom影响（几何独立）',
                    'R4: freedom=0.5 → R+8levels；freedom=1.0 → R+12levels',
                ]
            ),
            'lighting': PortraitParamRange(
                p_min=0, p_max=3, p_recommended=0,
                causal_notes=[
                    'R6: rembrandt→contrast=0.251(最优), split=0.226, loop=0.241, butterfly=0.233',
                    'R6: lighting影响contrast但不影响face分数',
                    'R6: direction_score需要|H-S|>0.05 → rembrandt/split有效',
                ],
                # 0=rembrandt, 1=split, 2=loop, 3=butterfly
            ),
            'bg_color': PortraitParamRange(
                p_min=0, p_max=3, p_recommended=2,
                causal_notes=[
                    'R3: bg=(30,25,20)+bright=1.2 → contrast 0.198→0.248 (+25%)',
                    'R3: bg变亮→face/bg差距扩大→contrast↑',
                    'bg_color编码: 0=(15,12,10) 1=(20,18,16) 2=(30,25,20) 3=(40,35,30)',
                ],
            ),
            'egg_factor': PortraitParamRange(
                p_min=1.0, p_max=1.35, p_recommended=1.20,
                causal_notes=[
                    'R5: egg_factor=1.20 → 下巴+1084像素(+1.6%), face=0.800',
                    'R5: c=0.28太激进，face像素腰斩至30029',
                    'R5: 眼窝Y_norm<0.5完全不受影响',
                    'R8: overlap=9105下巴/眼窝重叠=解剖学正确(gap=0)',
                ]
            ),
        }

    # ── 因果约束规则（核心）───────────────────────────────

    def apply(
        self,
        axiom_invert: Dict[str, Dict[str, Tuple[float, float]]],
        axiom_scores: Dict[str, float],
        bridge_metrics: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        将 axiom_math.invert_all() 的输出翻译为 portrait 参数建议

        Args:
            axiom_invert: axiom_math.invert_all() 的输出
                          {'light': {'contrast_sigma': (15.0, 25.0), ...}, ...}
            axiom_scores: 当前 axiom 分数 {'light': 0.82, 'growth': 0.07, ...}

        Returns:
            portrait_params: portrait 渲染参数建议
            causal_diagnostics: 每个 axiom 的因果诊断说明
            canNOT_actions: 当前参数空间无法满足的 axiom（MUST NOT 浪费算力）
        """
        result = {
            'portrait_params': {},
            'causal_diagnostics': {},
            'canNOT_actions': [],
            'must_actions': [],
            'debug': {},
            'bridge_insights': {},
        }


        # Phase 7 bridge metrics: geometry layer overrides semantic layer
        if bridge_metrics:
            topo = bridge_metrics.get('topology_score')
            if topo is not None:
                result['bridge_insights']['boundary_topology'] = topo
                if topo >= 0.90:
                    result['portrait_params']['egg_factor'] = 1.25
                    result['causal_diagnostics']['boundary_topology'] = [
                        'topology_score>=0.90: egg_factor=1.25 (topology-driven)'
                    ]
                elif topo >= 0.75:
                    result['portrait_params']['egg_factor'] = 1.20
                    result['causal_diagnostics']['boundary_topology'] = [
                        'topology_score>=0.75: egg_factor=1.20'
                    ]

            lyap = bridge_metrics.get('lyapunov')
            if lyap is not None:
                result['bridge_insights']['growth_lyapunov'] = lyap
                chaos = bridge_metrics.get('chaos_level', 'unknown')
                if lyap < -1.0:
                    result['canNOT_actions'].append({
                        'axiom': 'growth',
                        'reason': f'lyapunov={lyap:.2f} ({chaos}): dynamics stable, growth by geometry',
                        'cannot_solve_by': 'bright/freedom/lighting',
                        'requires': 'geometry upgrade: mesh or diffusion LoRA',
                        'effort_waste': 'parameter tuning futile',
                    })

            ent = bridge_metrics.get('entropy_global')
            if ent is not None:
                result['bridge_insights']['narrative_entropy'] = ent
                if ent < 3.5:
                    result['canNOT_actions'].append({
                        'axiom': 'narrative',
                        'reason': f'entropy_global={ent:.2f}<3.5: narrative entropy极低',
                        'cannot_solve_by': 'bright/freedom/lighting',
                        'requires': 'pose/expression change',
                        'effort_waste': 'parameter tuning futile',
                    })


        if 'light' in axiom_invert:
            inv = axiom_invert['light']
            diag = []
            params = {}

            # contrast_sigma 区间 → bright 参数
            if 'contrast_sigma' in inv:
                sig_min, sig_max = inv['contrast_sigma']
                # R3发现：bright=1.2时，σ≈20-25
                # 目标 contrast=0.248 → σ≈63（换算到[0,255]空间）
                # portrait: σ(face)/255 → 用bright调整
                if sig_max > 40:
                    # 高对比度需要 → bright↑ + rembrandt光照
                    params['bright'] = 1.35
                    diag.append('contrast_sigma高→bright=1.35拉高face均值')
                elif sig_max > 20:
                    params['bright'] = 1.2
                    diag.append('contrast_sigma适中→bright=1.2（稳定face_mean_V=0.660）')
                else:
                    params['bright'] = 0.9
                    diag.append('contrast_sigma低→bright=0.9降低face均值')

            # direction_diff 区间 → lighting 模式
            if 'direction_diff' in inv:
                dmin, dmax = inv['direction_diff']
                if dmax > 0.05:
                    # 需要方向光 → rembrandt 或 split
                    # R6: rembrandt contrast=0.251 > split=0.226
                    params['lighting'] = 0  # rembrandt
                    diag.append('direction_diff>0.05→rembrandt(contrast=0.251最优)')
                else:
                    # 均匀光 → loop
                    params['lighting'] = 2  # loop
                    diag.append('direction_diff≈0→loop均匀光')

            # dynamic_range → bg_color
            if 'dynamic_range' in inv:
                dyn_min, dyn_max = inv['dynamic_range']
                # R3: bg=(30,25,20)时contrast最优
                if dyn_max > 0.15:
                    params['bg_color'] = 2  # (30,25,20)
                    diag.append('dynamic_range高→bg=(30,25,20)扩大face/bg差距')
                else:
                    params['bg_color'] = 1  # (20,18,16)
                    diag.append('dynamic_range低→bg=(20,18,16)')

            result['portrait_params'].update(params)
            result['causal_diagnostics']['light'] = diag

        # ── Portrait 光照保底 ─────────────────────────────
        # 悟道成年礼修复（2026-04-20）：portrait 场景强制 rembrandt
        # rembrandt contrast=0.251 是所有光照模式中最高的
        # 如果 solver 没有给出 lighting 参数（light axiom 不在 invert 中），默认 rembrandt
        # 即使 direction_diff=0 选了 loop/butterfly，也要强制改回 rembrandt
        if 'lighting' not in result['portrait_params']:
            result['portrait_params']['lighting'] = 0  # rembrandt
            result['causal_diagnostics']['lighting_override'] = [
                '[Portrait保底] 强制rembrandt：portrait场景光照模式固定为rembrandt，contrast最优'
            ]
        elif result['portrait_params'].get('lighting') != 0:
            # direction_diff=0 导致选了 loop/butterfly → 覆盖为 rembrandt
            old_lt = result['portrait_params']['lighting']
            result['portrait_params']['lighting'] = 0  # rembrandt
            lt_names = {0: 'rembrandt', 1: 'split', 2: 'loop', 3: 'butterfly'}
            result['causal_diagnostics']['lighting_override'] = [
                f'[Portrait保底] 强制rembrandt：原{lt_names.get(old_lt, old_lt)}→rembrandt'
            ]


        # ── Growth axiom → portrait 参数 ─────────────────
        # portrait 的 growth 特点：正常值约 0.07（椭圆无五官）
        # growth 由 SSS 暖色/纹理模式决定，但 portrait 渲染参数（bright/freedom/lighting）
        # 无法改变 growth 的基本值范围（0.03~0.10）
        # 结论：growth 无论高低，都无法通过 portrait 参数改善 → 始终为 CANNOT
        if 'growth' in axiom_invert:
            result['canNOT_actions'].append({
                'axiom': 'growth',
                'reason': 'growth在axiom_invert中：portrait无参数可改善growth几何上限（0.03~0.10）',
                'cannot_solve_by': 'bright/freedom/lighting/bg_color',
                'requires': '几何升级：Mesh五官建模或Diffusion LoRA',
                'effort_waste': '调参100次不如1次Mesh',
            })

        # ── Boundary axiom → portrait 参数 ───────────────
        if 'boundary' in axiom_invert:
            inv = axiom_invert['boundary']
            diag = []

            if 'shape_count_min' in inv:
                n_min, n_max = inv['shape_count_min'], inv.get('shape_count_max', 99)
                # R2: freedom=0.58 → boundary=0.933（shape_count≈14）
                # R2: freedom=0.50 → boundary=0.267（shape_count≈4）
                if n_min >= 10:
                    # 高boundary目标 → freedom↑
                    result['portrait_params']['freedom'] = 0.85
                    diag.append('shape_count>=10→freedom=0.85（R2实测boundary+0.666）')
                elif n_min >= 5:
                    result['portrait_params']['freedom'] = 0.65
                    diag.append('shape_count 5-10→freedom=0.65')
                else:
                    result['portrait_params']['freedom'] = 0.5
                    diag.append('shape_count<5→freedom=0.5（已足够）')

            result['causal_diagnostics']['boundary'] = diag

        # ── Narrative axiom → portrait 参数 ───────────────
        # portrait 的 narrative 特点：正常值约 0.09（正面肖像无表情）
        # narrative 由姿态/表情/景别决定，但 portrait 参数无法改变正面肖像的基本 narrative 值
        # 结论：narrative 无论高低，都无法通过 portrait 参数改善 → 始终为 CANNOT
        if 'narrative' in axiom_invert:
            result['canNOT_actions'].append({
                'axiom': 'narrative',
                'reason': 'narrative在axiom_invert中：portrait无参数可改善narrative正面限制',
                'cannot_solve_by': 'bright/freedom/lighting/bg_color',
                'requires': '姿态变化或表情动画（超出portrait范畴）',
                'effort_waste': '调参无效，需要场景升级',
            })

        # ── Freedom axiom → portrait 参数 ─────────────────
        if 'freedom' in axiom_invert:
            inv = axiom_invert['freedom']
            diag = []

            if 'saturation_min' in inv:
                sat_min, sat_max = inv['saturation_min'], inv.get('saturation_max', 1.0)
                # R4: SSS暖色 saturation 来自暗部 R>G>B
                if sat_min > 0.15:
                    # 高saturation目标 → freedom↑（纹理感=色彩变化）
                    result['portrait_params']['freedom'] = 0.7
                    diag.append('saturation高→freedom=0.7（自然颗粒感）')
                else:
                    result['portrait_params']['freedom'] = 0.5
                    diag.append('saturation低→freedom=0.5（保守SSS暖色）')

            result['causal_diagnostics']['freedom'] = diag

        # ── Light axiom → portrait 参数（score→render 映射）────
        # 核心原则：
        #   1. 基于 light_score 选择最佳 lighting 类型
        #   2. 只有当 light_score 确实低时才调整 bright（避免降低已有好的参数）
        # 实测 portrait 分数：
        #   rembrandt: light=0.822（最强）→ 保持 rembrandt，不降低 bright
        #   split: light=0.745 → 保持 split，bright 保持 1.2
        #   loop: light=0.70 → 提升 bright，但不改变 lighting 类型
        light_score = axiom_scores.get('light', 0.5)
        diag = []
        light_type = None
        bright_override = None
        bg_override = None

        # 主要选择：基于 light_score（实测 portrait 渲染分数）
        #   rembrandt portrait: light=0.822 → rembrandt 最佳
        #   split portrait: light~0.745 → split 最佳
        #   loop portrait: light~0.70 → loop 最佳
        # 重要：不能用 Python 链式比较（elif x >= 0.70 < 0.80 是语法 bug）
        # 必须分开写！
        if light_score >= 0.80:
            light_type = 'rembrandt'
            bright_override = None
            diag.append('light=%.3f>=0.80: rembrandt（不调整bright）' % light_score)
        elif light_score >= 0.70:
            light_type = 'split'
            bright_override = None
            diag.append('light=%.3f>=0.70<0.80: split（保持）' % light_score)
        else:
            light_type = 'loop'
            bright_override = 1.15
            bg_override = (40, 35, 30)
            diag.append('light=%.3f<0.70: loop+bright=1.15（提升亮度）' % light_score)

        # 精细调整（仅当 light 在 axiom_invert 中时有意义）
        if 'light' in axiom_invert:
            # S1深红背景保护：当 boundary 已满分时，不切换布光模式
            # 原因：boundary=1.0 说明当前布光已完美，不应改动
            #       即使 direction_diff 触发 loop/split/butterfly，也保持 rembrandt
            boundary_score = axiom_scores.get('boundary', 0.0)
            if boundary_score >= 0.90:
                light_type = 'rembrandt'
                bright_override = 1.2
                diag.append('boundary=%.2f>=0.90 -> keep rembrandt' % boundary_score)
            else:
                inv = axiom_invert['light']
                dd_max = inv.get('direction_diff', (0, 0))[1]
                cs_max = inv.get('contrast_sigma', (0, 53))[1]
                dr_max = inv.get('dynamic_range', (0, 0.28))[1]

                # direction_diff 精细调整（仅在 light 弱时）
                if dd_max > 0.18:
                    light_type = 'butterfly'
                    bright_override = max(bright_override or 1.2, 1.15)
                    diag.append('direction_diff高->butterfly')
                elif dd_max > 0.15 and light_type == 'loop':
                    light_type = 'split'
                    bright_override = max(bright_override or 1.2, 1.10)
                    diag.append('direction_diff中->split')

                # contrast_sigma（仅当 light 弱时有意义）
                if cs_max > 30:
                    pass  # 保持当前的 bright_override
                elif cs_max < 15 and light_score < 0.70:
                    # 低对比且 light 弱 -> 提亮
                    bright_override = max(bright_override or 1.2, 1.20)
                    diag.append('contrast_sigma低+light弱->bright+0.20')

                # dynamic_range 精细调整
                if dr_max > 0.20:
                    bg_override = (20, 18, 16)
                    diag.append('dynamic_range高->bg=(20,18,16)')
                elif dr_max < 0.10 and bg_override is None:
                    bg_override = (40, 35, 30)
                    diag.append('dynamic_range低->bg=(40,35,30)')

        # 应用映射（只有设置了才覆盖）
        if light_type is not None:
            result['portrait_params']['lighting'] = light_type
        if bright_override is not None:
            result['portrait_params']['bright'] = bright_override
        if bg_override is not None:
            result['portrait_params']['bg_color'] = bg_override

        result['causal_diagnostics']['light'] = diag

        # ── Layout axiom → portrait 参数（feature→render 映射）────
        # invert_all 返回 layout 的 param_constraints:
        #   n_boundaries_min: 最小边界数量
        #   row_corr_target: 目标行相关性
        # 映射逻辑：n_boundaries 低 → egg_factor 略低（简化结构）
        if 'layout' in axiom_invert:
            inv = axiom_invert['layout']
            diag = []
            nb_min = inv.get('n_boundaries_min', 0)
            if nb_min < 3:
                result['portrait_params']['egg_factor'] = 1.15
                diag.append('n_boundaries<3→egg=1.15（简化轮廓）')
            elif nb_min < 5:
                result['portrait_params']['egg_factor'] = 1.20
                diag.append('n_boundaries<5→egg=1.20（标准椭圆）')
            else:
                result['portrait_params']['egg_factor'] = 1.25
                diag.append('n_boundaries>=5→egg=1.25（丰富结构）')
            result['causal_diagnostics']['layout'] = diag

        # ── Color axiom → portrait 参数（feature→render 映射）────
        # invert_all 返回 color 的 param_constraints:
        #   channel_error_max: (0, 61.2) — RGB误差上限
        # 高误差 → 需要调整 bright 来补偿感知色彩
        if 'color' in axiom_invert:
            inv = axiom_invert['color']
            diag = []
            err_max = inv.get('channel_error_max', (0, 61))[1]
            if err_max > 40:
                # 高误差 → bright 提亮 + rembrandt（增强R通道暖色）
                if result['portrait_params'].get('bright', 1.2) < 1.2:
                    result['portrait_params']['bright'] = 1.2
                if result['portrait_params'].get('lighting') == 'loop':
                    result['portrait_params']['lighting'] = 'rembrandt'
                diag.append('channel_error高→bright=1.2+rembrandt（R通道补偿）')
            elif err_max > 20:
                result['portrait_params']['bright'] = max(
                    result['portrait_params'].get('bright', 1.1), 1.15
                )
                diag.append('channel_error中→bright可+0.15（适度补偿）')
            result['causal_diagnostics']['color'] = diag
        elif 'color' in axiom_scores and axiom_scores['color'] < 0.5:
            # 无 param_constraints 但 color 弱 → 保守补偿
            result['must_actions'].append({
                'axiom': 'color',
                'reason': 'portrait的color弱（无param_constraints）',
                'try': 'bright=1.2 + rembrandt光照',
                'note': 'R4已验证bright提升R>G>B暖色调感',
            })

        # ── 合并默认参数 ─────────────────────────────────
        for param_name, param_range in self.PARAM_SPACE.items():
            if param_name not in result['portrait_params']:
                result['portrait_params'][param_name] = param_range.p_recommended

        # ── 解码枚举参数 ─────────────────────────────────
        lighting_map = {0: 'rembrandt', 1: 'split', 2: 'loop', 3: 'butterfly'}
        bg_map = {
            0: (15, 12, 10), 1: (20, 18, 16),
            2: (30, 25, 20), 3: (40, 35, 30),
        }
        lp = result['portrait_params']
        if isinstance(lp.get('lighting'), int):
            lp['lighting'] = lighting_map.get(lp['lighting'], 'rembrandt')
        if isinstance(lp.get('bg_color'), int):
            lp['bg_color'] = bg_map.get(lp['bg_color'], (30, 25, 20))

        result['debug']['axiom_invert_keys'] = list(axiom_invert.keys())
        result['debug']['axiom_score_keys'] = list(axiom_scores.keys())

        return result


# ═══════════════════════════════════════════════════════════
# Layer 1+2：完整求解器
# ═══════════════════════════════════════════════════════════

class PortraitConstraintSolver:
    """
    完整公理约束求解器

    流水线：
      axiom_scores (当前)
        → invert_all()      [Layer 1: axiom_math，道产出]
        → PortraitConstraintRules.apply()  [Layer 2: 因果规则，八戒产出]
        → portrait_params (目标)

    用法：
      solver = PortraitConstraintSolver(max_iter=5)
      result = solver.solve(
          current_scores={'light': 0.82, 'boundary': 0.27, 'growth': 0.07},
          target_scores={'light': 0.87, 'boundary': 0.93, 'growth': 0.20},
      )
      print(result['portrait_params'])

    输出：
      portrait_params: 渲染参数
      canNOT: 无法满足的公理（节省算力）
      must: 必须满足的公理（方向明确）
      diagnostics: 每个公理的因果说明
    """

    def __init__(self, max_iter: int = 5, tolerance: float = 0.05,
                 verbose: bool = False, scene_type: str = 'portrait'):
        self.max_iter = max_iter
        self.tolerance = tolerance
        self.verbose = verbose
        self.scene_type = scene_type  # 悟道成年礼新增：场景类型（portrait/manga/abstract）
        self.rules = PortraitConstraintRules()
        if not _AXIOM_MATH_OK:
            import warnings
            warnings.warn("axiom_math not found, using fallback rules only")

    def solve(
        self,
        current_scores: Dict[str, float],
        target_scores: Optional[Dict[str, float]] = None,
        bridge_metrics: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        求解 portrait 参数

        Args:
            current_scores: 当前 axiom 分数（从 axiom_verifier 获得）
            target_scores:  目标 axiom 分数（从 axiom_verifier 阈值或用户指定）
                            若为 None，使用各公理默认值目标
            bridge_metrics:  可选，从 axiom_data_adapter.get_bridge_summary() 获得
                            用于几何层精确感知：
                              - topology_score: boundary 拓扑质量（替代语义 score）
                              - lyapunov: growth 动力学稳定性（独立诊断）
                              - entropy_global: narrative 熵（独立诊断）
        """
        # 默认目标分数（基于 R2-R9 实测，portrait 专用版本）
        # portrait 的 growth/narrative 特点：
        #   - growth 正常值约 0.07（椭圆无五官，始终低）
        #   - narrative 正常值约 0.09（正面肖像无表情，始终低）
        #   - growth/narrative 的 HIGH 值（如 0.85）意味着 verifier 计算有误！
        # 因此 targets 是上限：超过上限 → CANNOT（计算错误），低于上限 → 可调

        # restore default target_scores for solve() backward compat
        if target_scores is None:
            target_scores = {
                'light': 0.87, 'growth': 0.09, 'color': 0.85,
                'layout': 0.85, 'narrative': 0.12, 'boundary': 0.25,
                'freedom': 0.20, 'causality': 0.25,
            }

        result = {
            'target_scores': target_scores,
            'current_scores': current_scores,
            'iterations': [],
            'final_params': {},
            'canNOT': [],
            'must': [],
            'converged': False,
            'conflict_decisions': [],        # 悟道成年礼新增
            'scene_type': self.scene_type,   # 场景类型
        }

        for iteration in range(self.max_iter):
            # 1. 计算弱公理：统一使用 _compute_weak()（场景感知）
            weak_axioms = self._compute_weak(current_scores, target_scores)
            weak = {axiom: target_scores.get(axiom, 0.5) for axiom in weak_axioms}
            result['weak'] = weak

            # 悟道成年礼：冲突仲裁层接入三层闭环
            # 感知层看到矛盾 → 悟道层识别类型 → 约束求解器排出优先级
            # 修复(2026-04-18)：冲突检测用 _compute_weak()（与 detect_conflicts 一致）
            # 注意：weak（给 PortraitConstraintRules.apply 用）保持原有逻辑不变
            conflict_decisions = []   # 初始化，避免 iteration>0 时未定义
            if iteration == 0:
                # 冲突检测：统一用 _compute_weak()（score<0.5，排除 growth/narrative/causality）
                # 这与 detect_conflicts() 完全一致，保证两边检测结果相同
                conflict_candidates = self._compute_weak(current_scores, target_scores)
                _use_threshold = 0.15  # 严格阈值（_compute_weak 已经做了 score<0.5 过滤）
                for i_ax, a in enumerate(conflict_candidates):
                    for b in conflict_candidates[i_ax+1:]:
                        _diff = abs(current_scores.get(a, 0.5) - current_scores.get(b, 0.5))
                        key = _get_conflict_key(a, b)
                        if key and _diff < _use_threshold:
                            decision = self.resolve_conflict(
                                axiom_a=a, axiom_b=b,
                                scene_type=self.scene_type,
                                scores=current_scores,
                            )
                            conflict_decisions.append(decision)
                            if self.verbose:
                                print(f"  [悟道冲突仲裁] {decision['conflict_name']}")
                                print(f"    winner={decision['winner']} > loser={decision['loser']}")
                                print(f"    让步: {decision['loser']} -> {decision['让步方向'][decision['loser']]}")
            result['conflict_decisions'].extend(conflict_decisions)

            if not weak and iteration == 0 and not conflict_decisions:
                # 所有公理已达标，且无冲突 → 提前返回
                if self.verbose:
                    print("所有公理已达标，无需调整")
                result['converged'] = True
                result['final_params'] = {
                    'bright': 1.2,
                    'freedom': 0.5,
                    'lighting': 'rembrandt',
                    'bg_color': (30, 25, 20),
                    'egg_factor': 1.20,
                }
                return result

            if self.verbose:
                print(f"\n=== 迭代 {iteration+1}/{self.max_iter} ===")
                print(f"弱公理: {weak}")

            # 2. Layer 1: axiom_math.invert_all（数学约束）
            # 修复(2026-04-18)：用 current_scores 而非 weak(target_scores)
            # 原因：PortraitConstraintRules 需要知道"当前分数对应的物理参数范围"来决策
            #       用目标分数做反演会导致方向差异被高估，错误触发 butterfly 布光
            # 示例：current light=0.371 → direction_diff≈0.14（正常）
            #       target light=0.87 → direction_diff≈0.29（触发蝴蝶布光，错误！）
            if _AXIOM_MATH_OK:
                try:
                    invert_output = invert_all(current_scores)
                except Exception as e:
                    invert_output = {}
                    if self.verbose:
                        print(f"invert_all 失败: {e}")
            else:
                invert_output = {}

            # 3. Layer 2: 因果约束规则（真实参数）
            # 悟道闭环 Phase 7：bridge_metrics 来自三座桥的数学分析
            # 几何层比语义层更精确——boundary topology_score=0.91 远比 boundary score=0.27 可靠
            iter_result = self.rules.apply(invert_output, current_scores, bridge_metrics)

            # 记录迭代
            iter_record = {
                'iteration': iteration + 1,
                'weak_axioms': weak,
                'portrait_params': iter_result['portrait_params'],
                'canNOT': iter_result['canNOT_actions'],
            }
            result['iterations'].append(iter_record)
            # 去重：只添加尚未存在的 axiom（避免 5次迭代 × 2items = 10个重复）
            existing_names = {a['axiom'] for a in result['canNOT']}
            for item in iter_result['canNOT_actions']:
                if item['axiom'] not in existing_names:
                    result['canNOT'].append(item)
                    existing_names.add(item['axiom'])
            existing_must = {a['axiom'] for a in result['must']}
            for item in iter_result['must_actions']:
                if item['axiom'] not in existing_must:
                    result['must'].append(item)
                    existing_must.add(item['axiom'])

            # 4. 检查收敛
            canNOT_names = {a['axiom'] for a in iter_result['canNOT_actions']}
            remaining_weak = {k: v for k, v in weak.items() if k not in canNOT_names}

            if not remaining_weak or iteration >= self.max_iter - 1:
                # 悟道成年礼修复：conflict_decisions 的 adjustment 要真正生效
                final_params = dict(iter_result['portrait_params'])
                # winner保持不变已经在params里，这里处理loser的让步
                for decision in result['conflict_decisions']:
                    adj = decision.get('adjustment', {})
                    loser = decision.get('loser', '')
                    winner = decision.get('winner', '')
                    confidence = decision.get('confidence', 0.5)

                    if confidence < 0.5:
                        # 无效决策，跳过
                        continue

                    # 悟道成年礼核心：loser的让步参数直接注入final_params
                    # 场景：growth↔boundary → boundary守，growth让步
                    if loser == 'growth' and 'growth' not in canNOT_names:
                        # growth让步：降低freedom期望（因为freedom和growth竞争）
                        if 'freedom' in final_params:
                            final_params['freedom'] = min(final_params.get('freedom', 0.5) + 0.10, 0.85)

                    # 场景：light↔freedom → light守，freedom让步
                    if loser == 'freedom' and winner == 'light':
                        boundary_score = current_scores.get('boundary', 0.0)
                        if boundary_score >= 0.8:
                            # ========================================================
                            # 悟道成年礼盲点1修复：S1 boundary保护
                            # boundary强时，禁止降低bright（1.2→1.15会破坏boundary）
                            # bright=1.2已知最优，锁定它
                            # ========================================================
                            final_params['bright'] = 1.2
                            # freedom让步值从adjustment动态获取（loser='freedom'分支已计算）
                            adj = next((d for d in result['conflict_decisions']
                                        if d.get('loser') == 'freedom'), {})
                            freedom_adj = adj.get('adjustment', {}).get('freedom', 0.7)
                            final_params['freedom'] = freedom_adj
                        else:
                            # boundary不强时：自由调整
                            if 'bright' in final_params:
                                final_params['bright'] = max(final_params.get('bright', 1.2) - 0.05, 0.8)
                            freedom_adj = next((d for d in result['conflict_decisions']
                                              if d.get('loser') == 'freedom'), {}).get('adjustment', {}).get('freedom', 0.5)
                            final_params['freedom'] = freedom_adj

                    # 场景：color是loser时的特殊处理
                    if loser == 'color' and winner in ('boundary', 'light'):
                        # color让步：saturation_max已通过rembrandt布光隐式控制
                        # 这里显式加一条：降低saturation相关参数
                        pass  # 已经在PortraitConstraintRules里处理

                result['final_params'] = final_params
                result['converged'] = (iteration < self.max_iter - 1)
                break

        return result

    def diagnose(self, scores: Dict[str, float]) -> Dict[str, Any]:
        """
        诊断当前 axiom 分数：哪些可调，哪些是几何限制

        Returns:
            可调 axiom 列表 + 几何限制 axiom 列表 + 参数建议
        """
        if not _AXIOM_MATH_OK:
            return {'error': 'axiom_math not available'}

        invert_output = invert_all({k: v for k, v in scores.items() if v < 0.5})
        result = self.rules.apply(invert_output, scores)

        return {
            'current_scores': scores,
            'adjustable_axioms': [a['axiom'] for a in result['must_actions']],
            'geometric_limits': [a['axiom'] for a in result['canNOT_actions']],
            'portrait_params': result['portrait_params'],
            'diagnostics': result['causal_diagnostics'],
            'effort_waste_prevention': result['canNOT_actions'],
        }


    # ═══════════════════════════════════════════════════════════
    # 悟道三层闭环·冲突仲裁
    # 悟道成年礼任务一：resolve_conflict() 方法
    # ═══════════════════════════════════════════════════════════

    def resolve_conflict(
        self,
        axiom_a: str,
        axiom_b: str,
        scene_type: str = 'portrait',
        scores: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        悟道冲突仲裁：给定两个冲突的公理，返回优先级决策。

        核心使命：在公理冲突时，排出优先级，让悟道体系在矛盾中精确走那条缝。

        Args:
            axiom_a: 公理名，如 'color'
            axiom_b: 公理名，如 'boundary'
            scene_type: 场景类型 portrait | manga | abstract
            scores: 当前公理分数 {axiom_name: score}，用于辅助决策

        Returns:
            {
                'winner': 'boundary',                    # 优先保留的公理
                'loser': 'color',                       # 需要让步的公理
                '让步方向': {
                    'winner': '保持不变',
                    'loser': '降低饱和度至 0.7，或透明叠加',
                },
                'confidence': 0.85,                     # 决策置信度
                'reason': '空间边界是硬约束，IoU=0 不可妥协',
                'geometry_check': '高光像素 ∩ 高饱和像素 = ∅',  # 几何验证
                'scene_type': 'portrait',
                'conflict_name': '色彩强调区 ↔ 空间边界',
                'adjustment': {'saturation_max': 0.7},  # 下传给渲染层的参数
            }

        验收标准：
            输入 resolve_conflict('color', 'boundary', 'portrait')
            → winner=boundary
            输入 resolve_conflict('color', 'layout', 'manga')
            → winner 偏向 color
        """
        scores = scores or {}

        key = _get_conflict_key(axiom_a, axiom_b)
        if key is None:
            # ── LLM 概率直觉层 ──────────────────────────────────
            # 悟道成年礼补完：当预定义规则覆盖不到时，
            # 用大模型的对齐直觉做语义仲裁（介于规则(0.80+)和盲分(0.50)之间）
            llm_result = _call_llm_judgment(axiom_a, axiom_b, scores, scene_type)

            if llm_result is not None:
                winner_llm = llm_result['winner']
                loser_llm = llm_result['loser']
                winner_sem = _axiom_semantic_description(winner_llm)
                loser_sem = _axiom_semantic_description(loser_llm)
                return {
                    'winner': winner_llm,
                    'loser': loser_llm,
                    '让步方向': {winner_llm: '保持不变', loser_llm: '降低参数值'},
                    'confidence': llm_result['confidence'],
                    'reason': f'[LLM直觉] {llm_result["reason"]} '
                              f'({winner_llm}({scores.get(winner_llm, 0.5):.2f}) > {loser_llm}({scores.get(loser_llm, 0.5):.2f}))',
                    'scene_type': scene_type,
                    'conflict_name': f'{axiom_a} ↔ {axiom_b}（LLM语义仲裁）',
                    'adjustment': {},
                    'geometry_check': None,
                    'llm_intuition': True,
                    '_llm_raw': llm_result,
                }

            # ── 分数启发兜底（LLM 不可用时的最后防线）───────────
            # 置信度 = 0.50，明确标记为"盲判断"
            score_a = scores.get(axiom_a, 0.5)
            score_b = scores.get(axiom_b, 0.5)
            winner_raw = axiom_a if score_a >= score_b else axiom_b
            loser_raw = axiom_b if winner_raw == axiom_a else axiom_a
            return {
                'winner': winner_raw,
                'loser': loser_raw,
                '让步方向': {winner_raw: '保持不变', loser_raw: '降低参数值'},
                'confidence': 0.50,
                'reason': f'[盲分启发] 无预定义规则，无LLM→分数裁决：'
                          f'{winner_raw}({score_a:.2f}) vs {loser_raw}({score_b:.2f})',
                'scene_type': scene_type,
                'conflict_name': f'{axiom_a} ↔ {axiom_b}（无预定义规则）',
                'adjustment': {},
                'geometry_check': None,
                'llm_intuition': False,
            }

        rule = _CONFLICT_RULES[key]

        # 决定 winner/loser
        if rule['winner'] == 'scene_dependent':
            scene_rules = rule['scene_rules']
            if scene_type not in scene_rules:
                scene_type = 'portrait'  # 默认 fallback
            decision = scene_rules.get(scene_type, scene_rules['portrait'])
            winner = decision['winner']
            loser = decision['loser']
            weights = decision['weight']
        else:
            winner = rule['winner']
            loser = rule['loser']
            weights = None

        # 置信度：硬约束 > 软约束 > 场景依赖
        if winner in ('boundary', 'light'):  # 硬约束公理
            confidence = 0.90
            reason_base = f'{winner}是硬约束，{loser}让步'
        elif rule['winner'] == 'scene_dependent':
            confidence = 0.75
            reason_base = f'scene_type={scene_type}，{weights}'
        else:
            confidence = 0.80
            reason_base = rule['rule']

        # 构建让步方向
        concession = rule.get('concession', {})
        winner_action = concession.get(winner, '保持不变')
        loser_action = concession.get(loser, '降低参数值')

        # 下传给渲染层的具体参数调整
        adjustment = {}
        if loser == 'color' and winner == 'boundary':
            adjustment = {
                'saturation_max': 0.7,
                'use_transparent_overlay': True,  # 透明叠加，不占空间
                'alpha': 0.25,
            }
        elif loser == 'color' and winner == 'layout':
            adjustment = {
                'saturation_max': 0.6,
                'use_background_layer': True,    # 情感色退到背景层
            }
        elif loser == 'color' and winner == 'light':
            adjustment = {
                'saturation_max_in_highlight': 0.7,  # 高光区饱和度上限
                'luminance_max_in_saturation': 0.85,  # 最高饱和区明度上限
            }
        elif loser == 'layout' and winner == 'color':
            adjustment = {
                'allow_emotion_dominant': True,
                'layout_weight_ratio': weights.get('layout', 0.4) if weights else 0.4,
            }
        # ============================================================
        # 悟道成年礼修复2：loser=freedom 动态让步
        # 盲点：adjustment为空{} → freedom用默认值0.5 → solver错误调整bright诱发boundary崩溃
        # 修复：loser=freedom时，根据 gap 动态计算让步值
        # ============================================================
        elif loser == 'freedom':
            freedom_score = scores.get('freedom', 0.5)
            # 动态让步：基础值 + gap系数
            # gap = winner_score - freedom_score（winner通常比freedom高）
            winner_score = scores.get(winner, 0.5)
            gap = max(0, winner_score - freedom_score)
            # freedom让步 = 0.5 + gap*0.5，上限0.9（保留一定纹理信息）
            freedom_adj = min(0.5 + gap * 0.5, 0.9)
            adjustment = {'freedom': round(freedom_adj, 3)}
        # ============================================================
        # 悟道成年礼修复1：boundary保护规则
        # 盲点：S1 boundary初始1.0，被rembrandt布光破坏（1.0→0.933）
        # 根因：light↔freedom规则触发rembrandt，但bright=1.15对boundary有非线性负影响
        # 修复：boundary强时（≥0.8）→ 保持bright=1.2，禁止触发rembrandt布光
        # ============================================================
        elif loser == 'boundary':
            boundary_score = scores.get('boundary', 0.0)
            if boundary_score >= 0.8:
                # boundary强保护：bright=1.2（已知最优），禁止布光模式变化
                adjustment = {
                    'bright': 1.2,          # 已知最优值，不允许降低
                    '_lock_lighting': True,  # 标记：锁定当前布光，不触发rembrandt
                }

        # 输出结果
        return {
            'winner': winner,
            'loser': loser,
            '让步方向': {
                winner: winner_action,
                loser: loser_action,
            },
            'confidence': confidence,
            'reason': reason_base,
            'scene_type': scene_type,
            'conflict_name': rule['name'],
            'adjustment': adjustment,
            'geometry_check': rule.get('geometry'),
            'rule_source': '悟道三层闭环·冲突仲裁层',
        }

    # ============================================================
    # 悟道成年礼核心：弱公理计算必须在所有调用点保持一致
    # 规则：score < 0.5（固定阈值），不依赖 target_scores
    # ============================================================
    def _compute_weak(
        self,
        scores: Dict[str, float],
        target_scores: Optional[Dict[str, float]] = None,
    ) -> List[str]:
        """
        计算弱公理列表（统一入口，确保 solve() 和 detect_conflicts() 结果一致）

        规则（2026-04-20 修复）：
        1. 默认阈值：score < 0.5 为弱
        2. 几何公理（growth/narrative/causality）在 portrait 场景下通常受几何限制，
           但如果 target_scores 明确指定了较高目标，则不排除
        3. 按 scene_type 调整阈值：
           - portrait: 几何公理默认排除（除非明确指定目标）
           - manga/abstract: 不排除任何公理
        """
        # 场景感知：portrait 场景下的几何公理
        geometric_axioms = {'growth', 'narrative', 'causality'}
        is_portrait = getattr(self, 'scene_type', 'portrait') == 'portrait'

        # 默认目标分数（来自 solve() 的默认值）
        default_targets = {
            'light': 0.87, 'growth': 0.09, 'color': 0.85,
            'layout': 0.85, 'narrative': 0.12, 'boundary': 0.25,
            'freedom': 0.20, 'causality': 0.25,
        }

        weak = []
        for axiom, score in scores.items():
            # 基础判断：score < 0.5
            if score >= 0.5:
                continue

            # 几何公理的特殊处理
            if axiom in geometric_axioms and is_portrait:
                # 检查是否有明确的目标指定（高于默认值）
                target = (target_scores or {}).get(axiom, default_targets.get(axiom, 0.5))
                default_target = default_targets.get(axiom, 0.5)

                # 如果目标就是默认值（几何限制），则排除
                if abs(target - default_target) < 0.01:
                    continue  # 跳过几何公理

            weak.append(axiom)

        return weak

    def detect_conflicts(
        self,
        scores: Dict[str, float],
        threshold: float = 0.15,
        target_scores: Optional[Dict[str, float]] = None,
    ) -> List[Dict[str, Any]]:
        """
        从公理分数中检测是否存在冲突对。

        冲突定义：两个公理同时处于低分区间（差值 < threshold）
        这种情况下，两者的调整方向可能互相矛盾。

        Args:
            scores: {axiom_name: score}
            threshold: 差值阈值，默认 0.15（差值 < 0.15 视为潜在冲突）
            target_scores: 可选，目标公理分数。若提供则用目标感知检测，
                          比硬编码0.5更准确。
        """
        # 统一用 _compute_weak()（与 solve() 共用，保证一致性）
        weak_for_conflict = self._compute_weak(scores, target_scores)

        detected = []
        axioms = weak_for_conflict

        for i, a in enumerate(axioms):
            for b in axioms[i+1:]:
                sa, sb = scores.get(a, 0.5), scores.get(b, 0.5)
                diff = abs(sa - sb)
                avg = (sa + sb) / 2

                # 检测条件：两者都低分 且 差值小
                # 修复(2026-04-18)：
                # - 目标感知模式：用弱公理列表（排除growth/narrative/causality后）检测，差值小即冲突
                # - 旧模式：avg<0.45 AND diff<0.15
                # 目标感知模式：放宽阈值至0.35（弱公理范围广）
                _dc_threshold = 0.35 if target_scores is not None else 0.15
                if target_scores is not None:
                    is_conflict = (diff < _dc_threshold)
                else:
                    is_conflict = (avg < 0.45 and diff < threshold)
                if is_conflict:
                    key = _get_conflict_key(a, b)
                    if key:
                        conflict_info = {
                            'axiom_pair': (a, b),
                            'scores': {a: sa, b: sb},
                            'diff': diff,
                            'avg': avg,
                            'has_rule': True,
                            'conflict_name': _CONFLICT_RULES[key]['name'],
                        }
                    else:
                        conflict_info = {
                            'axiom_pair': (a, b),
                            'scores': {a: sa, b: sb},
                            'diff': diff,
                            'avg': avg,
                            'has_rule': False,
                            'conflict_name': f'{a} ↔ {b}（无预定义规则）',
                        }
                    detected.append(conflict_info)

        return detected

    # ═══════════════════════════════════════════════════════════
    # 测试 & Demo
    # ═══════════════════════════════════════════════════════════

def _test_resolve_conflict():
    """悟道成年礼任务一测试：resolve_conflict()"""
    print("=" * 55)
    print("悟道成年礼 M1：resolve_conflict() 方法测试")
    print("=" * 55)

    solver = PortraitConstraintSolver(verbose=True)

    # ── 测试一：冲突一 color ↔ boundary ──
    print("\n[测试一] 色彩强调 ↔ 空间边界")
    r1 = solver.resolve_conflict('color', 'boundary', 'portrait')
    print(f"  winner: {r1['winner']} (预期: boundary)")
    print(f"  loser: {r1['loser']} (预期: color)")
    print(f"  confidence: {r1['confidence']}")
    print(f"  让步方向: {r1['让步方向']}")
    print(f"  渲染参数: {r1['adjustment']}")
    t1_pass = r1['winner'] == 'boundary' and r1['loser'] == 'color'
    print(f"  [PASS]" if t1_pass else f"  [FAIL]")

    # ── 测试二：冲突二 color ↔ layout (portrait场景) ──
    print("\n[测试二] 情感色 ↔ 视觉权重 (scene=portrait)")
    r2 = solver.resolve_conflict('color', 'layout', 'portrait')
    print(f"  winner: {r2['winner']} (预期: layout)")
    print(f"  loser: {r2['loser']} (预期: color)")
    print(f"  confidence: {r2['confidence']}")
    t2_pass = r2['winner'] == 'layout' and r2['loser'] == 'color'
    print(f"  [PASS]" if t2_pass else f"  [FAIL]")

    # ── 测试三：冲突二 manga场景 ──
    print("\n[测试三] 情感色 ↔ 视觉权重 (scene=manga)")
    solver_manga = PortraitConstraintSolver(scene_type='manga', verbose=False)
    r3 = solver_manga.resolve_conflict('color', 'layout', 'manga')
    print(f"  winner: {r3['winner']} (预期: color)")
    print(f"  loser: {r3['loser']} (预期: layout)")
    t3_pass = r3['winner'] == 'color' and r3['loser'] == 'layout'
    print(f"  [PASS]" if t3_pass else f"  [FAIL]")

    # ── 测试四：冲突二 abstract场景 ──
    print("\n[测试四] 情感色 ↔ 视觉权重 (scene=abstract)")
    solver_abstract = PortraitConstraintSolver(scene_type='abstract', verbose=False)
    r4 = solver_abstract.resolve_conflict('color', 'layout', 'abstract')
    print(f"  winner: {r4['winner']} (预期: color)")
    t4_pass = r4['winner'] == 'color'
    print(f"  [PASS]" if t4_pass else f"  [FAIL]")

    # ── 测试五：冲突三 light ↔ color ──
    print("\n[测试五] 光影体积 ↔ 色彩饱和度")
    r5 = solver.resolve_conflict('light', 'color', 'portrait')
    print(f"  winner: {r5['winner']} (预期: light)")
    print(f"  loser: {r5['loser']} (预期: color)")
    print(f"  渲染参数: {r5['adjustment']}")
    t5_pass = r5['winner'] == 'light' and r5['loser'] == 'color'
    print(f"  [PASS]" if t5_pass else f"  [FAIL]")

    # ── 测试六：无预定义规则 ──
    print("\n[测试六] 无预定义规则（分数启发）")
    scores = {'light': 0.82, 'color': 0.45}
    r6 = solver.resolve_conflict('growth', 'narrative', 'portrait', scores=scores)
    print(f"  winner: {r6['winner']} (预期: light 或无预定义)")
    print(f"  confidence: {r6['confidence']} (预期: 0.50)")
    t6_pass = r6['confidence'] == 0.50
    print(f"  [PASS]" if t6_pass else f"  [FAIL]")

    # ── 汇总 ──
    results = [t1_pass, t2_pass, t3_pass, t4_pass, t5_pass, t6_pass]
    passed = sum(results)
    print(f"\n  M1 里程碑测试结果: {passed}/{len(results)} PASS")
    if passed == len(results):
        print("  [M1 MILESTONE ACHIEVED] resolve_conflict() 方法就绪！")
    return passed == len(results)


def _test_constraint_solver():
    """测试 constraint_solver"""
    print("=== constraint_solver 测试 ===\n")

    solver = PortraitConstraintSolver(verbose=True)

    # 场景1：R0基准状态（来自P1-4实测）
    print("【场景1】R0基准状态（来自P1-4实验数据）")
    r0_scores = {
        'light':     0.822,  # R0实测
        'growth':    0.070,  # R0实测
        'color':     0.85,   # 估算
        'layout':    0.851,  # 道实测
        'narrative': 0.088,  # R0实测
        'boundary':  0.267,  # R0实测
        'freedom':   0.270,  # R0实测
        'causality': 0.25,   # 估算
    }
    result = solver.solve(current_scores=r0_scores)
    print("\n最终参数:", result['final_params'])
    print("几何限制（CANNOT）:", [a['axiom'] for a in result['canNOT']])
    print("可调（MUST）:", [a['axiom'] for a in result['must']])
    print()

    # 场景2：诊断模式
    print("【场景2】诊断模式")
    diag = solver.diagnose(r0_scores)
    print("可调 axiom:", diag['adjustable_axioms'])
    print("几何限制:", diag['geometric_limits'])
    print("参数建议:", diag['portrait_params'])
    print()

    # 场景3：P1-4已调状态
    print("【场景3】P1-4已调状态（guidance后）")
    r1_scores = {
        'light':     0.822,
        'growth':    0.070,  # guidance无效
        'color':     0.85,
        'layout':    0.851,
        'narrative': 0.088,  # guidance无效
        'boundary':  0.933,  # freedom=0.58后暴涨
        'freedom':   0.272,
        'causality': 0.25,
    }
    result2 = solver.solve(current_scores=r1_scores)
    print("最终参数:", result2['final_params'])
    print("CANNOT:", [a['axiom'] for a in result2['canNOT']])
    print()

    print("=== 测试完成 ===")


if __name__ == '__main__':
    print("\n" + "=" * 55)
    print("悟道成年礼测试")
    print("=" * 55)
    m1_ok = _test_resolve_conflict()
    print("\n" + "-" * 55)
    _test_constraint_solver()
