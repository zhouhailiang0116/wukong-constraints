# -*- coding: utf-8 -*-
"""
wukong_constraints/examples/demo_constraints.py

悟空法则体系 — 约束演示

演示如何使用core模块调用各公理
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from core import AxiomSystem, ConstraintRenderer, ConstraintValidator

W, H = 512, 512


def main():
    print("=== 悟空法则约束体系演示 ===")
    
    # 1. 加载公理系统
    axioms_dir = os.path.join(os.path.dirname(__file__), '..', 'axioms')
    system = AxiomSystem(axioms_dir)
    
    print("\n[可用公理]")
    for a in system.list_axioms():
        status = 'OK' if a['exists'] else 'MISSING'
        print(f"  {a['name']}: {a['file']} [{status}]")
    
    # 2. 渲染器
    renderer = ConstraintRenderer(width=W, height=H)
    
    print("\n[渲染帧]")
    os.makedirs(r'C:\Users\Public\Pictures\wukong_constraints', exist_ok=True)
    
    for i in range(0, 100, 10):
        img = renderer.render(frame=i, axioms=['growth', 'light'])
        path = rf'C:\Users\Public\Pictures\wukong_constraints\frame_{i:04d}.png'
        img.save(path)
        print(f"  帧 {i}: {path}")
    
    # 3. 验证器
    validator = ConstraintValidator()
    print("\n[验证规则]")
    for name in ['growth', 'light', 'color', 'layout']:
        rule = validator.rules.get(name, {})
        print(f"  {name}: {rule}")
    
    print("\n演示完成！")


if __name__ == '__main__':
    main()
