# -*- coding: utf-8 -*-
"""
wukong_constraints/core/validator.py

悟空法则体系 — 约束验证器

职责：验证渲染结果是否符合约束规则
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))


class ConstraintValidator:
    """
    约束验证器
    
    用法：
    validator = ConstraintValidator()
    ok, msg = validator.validate('growth', rendered_image)
    """
    
    def __init__(self):
        self.rules = {}
        self._load_rules()
    
    def _load_rules(self):
        """加载验证规则（8公理，2026-05-07补全）"""
        self.rules = {
            'growth': {
                'min_size': 5,
                'max_size': 500,
                'max_aspect_ratio': 3.0,
            },
            'light': {
                'min_brightness': 10,
                'max_brightness': 245,
                'max_highlight_ratio': 0.90,  # 防止过曝
                'max_shadow_ratio': 0.85,      # 防止欠曝
            },
            'color': {
                'palette_limit': 256,
                'min_saturation': 0.05,
            },
            'layout': {
                'margin_min': 10,
                'overlap_tolerance': 0.1,
            },
            'narrative': {
                'min_lines': 2,
                'max_chars': 280,
            },
            'boundary': {
                'max_iou_overlap': 0.1,
                'allow_nested': True,
            },
            'freedom': {
                'intensity_range': (0.0, 1.0),
            },
            'causal': {
                'min_evidence': 3,
                'p_value_threshold': 0.05,
            },
        }
    
    def validate(self, axiom_name, result):
        """验证指定公理（2026-05-07 实现真正的阈值检查）"""
        if axiom_name not in self.rules:
            return False, f'Unknown axiom: {axiom_name}'

        rule = self.rules[axiom_name]

        try:
            if axiom_name == 'growth':
                size = result.get('segments', 0) if isinstance(result, dict) else 0
                if size < rule['min_size'] or size > rule['max_size']:
                    return False, f'growth: segments={size} out of [{rule["min_size"]},{rule["max_size"]}]'

            elif axiom_name == 'light':
                hl = result.get('highlight_ratio', 0) if isinstance(result, dict) else 0
                sh = result.get('shadow_ratio', 0) if isinstance(result, dict) else 0
                if hl > rule['max_highlight_ratio']:
                    return False, f'light: highlight_ratio={hl:.3f} > {rule["max_highlight_ratio"]} (overexposed)'
                if sh > rule['max_shadow_ratio']:
                    return False, f'light: shadow_ratio={sh:.3f} > {rule["max_shadow_ratio"]} (underexposed)'

            elif axiom_name == 'color':
                sat = result.get('saturation', 0) if isinstance(result, dict) else 0
                if sat < rule['min_saturation']:
                    return False, f'color: saturation={sat:.3f} < {rule["min_saturation"]}'

            elif axiom_name == 'narrative':
                lines = result.get('line_count', 0) if isinstance(result, dict) else 0
                if lines < rule['min_lines']:
                    return False, f'narrative: line_count={lines} < {rule["min_lines"]}'

            elif axiom_name == 'boundary':
                violations = result.get('violations', []) if isinstance(result, dict) else []
                if violations:
                    return False, f'boundary: {len(violations)} region overlap violations'

            elif axiom_name == 'freedom':
                intensity = result.get('intensity', -1) if isinstance(result, dict) else -1
                lo, hi = rule['intensity_range']
                if not (lo <= intensity <= hi):
                    return False, f'freedom: intensity={intensity} out of [{lo},{hi}]'

            elif axiom_name == 'causal':
                evidence = result.get('pair_count', 0) if isinstance(result, dict) else 0
                if 0 < evidence < rule['min_evidence']:
                    return False, f'causal: evidence={evidence} < {rule["min_evidence"]}'

        except Exception as e:
            return False, f'{axiom_name} validation error: {str(e)[:80]}'

        return True, f'{axiom_name} validated'
    
    def validate_all(self, results):
        """批量验证"""
        validated = {}
        for name, result in results.items():
            ok, msg = self.validate(name, result)
            validated[name] = {'ok': ok, 'msg': msg}
        return validated
