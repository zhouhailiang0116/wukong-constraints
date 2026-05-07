# -*- coding: utf-8 -*-
"""
wukong_constraints/core/axioms.py

悟空法则体系 — 公理连接器

职责：从axioms/目录加载各公理，提供统一访问接口
"""

import os
import importlib.util
import sys

# 公理映射（8公理完整注册，2026-05-07补全）
AXIOM_FILES = {
    'growth':    'axiom1_growth.py',
    'light':     'axiom2_light.py',
    'color':     'axiom3_color.py',
    'layout':    'axiom4_layout.py',
    'narrative': 'axiom5_narrative.py',
    'boundary':  'axiom6_boundary.py',
    'freedom':   'axiom7_freedom.py',
    'causal':    'axiom8_causal.py',
}


class AxiomSystem:
    """
    统一公理访问接口
    
    用法：
    axioms = AxiomSystem('C:/path/to/axioms')
    growth = axioms.get('growth')
    light = axioms.get('light')
    """
    
    def __init__(self, axioms_dir=None):
        if axioms_dir is None:
            axioms_dir = os.path.join(os.path.dirname(__file__), '..', 'axioms')
        self.axioms_dir = os.path.abspath(axioms_dir)
        self._cache = {}
    
    def get(self, name):
        """获取指定公理"""
        if name in self._cache:
            return self._cache[name]
        
        if name not in AXIOM_FILES:
            raise ValueError(f'Unknown axiom: {name}. Available: {list(AXIOM_FILES.keys())}')
        
        filepath = os.path.join(self.axioms_dir, AXIOM_FILES[name])
        if not os.path.exists(filepath):
            raise FileNotFoundError(f'Axiom file not found: {filepath}')
        
        # 动态加载模块
        spec = importlib.util.spec_from_file_location(f'axiom_{name}', filepath)
        module = importlib.util.module_from_spec(spec)
        sys.modules[f'axiom_{name}'] = module
        spec.loader.exec_module(module)
        
        self._cache[name] = module
        return module
    
    def list_axioms(self):
        """列出所有可用公理"""
        available = []
        for name, filename in AXIOM_FILES.items():
            filepath = os.path.join(self.axioms_dir, filename)
            available.append({
                'name': name,
                'file': filename,
                'exists': os.path.exists(filepath)
            })
        return available
