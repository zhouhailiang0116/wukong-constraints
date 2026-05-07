# -*- coding: utf-8 -*-
"""
wukong_constraints/core/__init__.py

悟空法则约束体系 — 核心模块

职责：连接生长、光、色、布局四大公理，提供统一的约束渲染接口
"""

from .axioms import AxiomSystem
from .renderer import ConstraintRenderer
from .validator import ConstraintValidator
from . import constraint_solver  # Week 2: axiom约束求解器（道+八戒双线产出）

__all__ = ['AxiomSystem', 'ConstraintRenderer', 'ConstraintValidator', 'constraint_solver']
