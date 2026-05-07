# -*- coding: utf-8 -*-
"""
wukong_constraints/core/renderer.py

悟空法则体系 — 约束渲染器

职责：调用各公理生成约束图像（生长→光→色→布局）
"""

from PIL import Image, ImageDraw
import sys, os

# 添加axioms路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'axioms'))


class ConstraintRenderer:
    """
    约束渲染器
    
    按公理顺序渲染：生长(骨架) → 光(体积) → 色(情绪) → 布局(结构)
    
    用法：
    renderer = ConstraintRenderer(width=512, height=512)
    img = renderer.render(lesson='egg_growth', frame=24)
    img.save('output.png')
    """
    
    def __init__(self, width=512, height=512, bg_color=(20, 20, 30)):
        self.width = width
        self.height = height
        self.bg_color = bg_color
        self.axioms = {}
    
    def load_axiom(self, name):
        """加载指定公理"""
        if name in self.axioms:
            return self.axioms[name]
        
        axiom_map = {
            'growth': 'axiom1_growth',
            'light': 'axiom2_light',
            'color': 'axiom3_color',
            'layout': 'axiom4_layout',
        }
        
        if name not in axiom_map:
            raise ValueError(f'Unknown axiom: {name}')
        
        try:
            module = __import__(axiom_map[name])
            self.axioms[name] = module
            return module
        except ImportError:
            print(f'Warning: axiom {name} not loaded')
            return None
    
    def render(self, lesson=None, frame=0, axioms=None):
        """
        渲染单帧
        
        lesson: 课程名（如 'egg_growth'）
        frame: 帧号（决定进度）
        axioms: 要启用的公理列表
        """
        img = Image.new('RGB', (self.width, self.height), self.bg_color)
        draw = ImageDraw.Draw(img)
        
        if axioms is None:
            axioms = ['growth', 'light', 'color', 'layout']
        
        t = frame / 100.0  # 归一化时间
        
        # 按顺序调用各公理
        for axiom_name in axioms:
            module = self.load_axiom(axiom_name)
            if module and hasattr(module, 'render'):
                try:
                    module.render(draw, t, self.width, self.height)
                except Exception as e:
                    print(f'Warning: {axiom_name} render error: {e}')
        
        return img
    
    def render_sequence(self, lesson, total_frames=100, output_dir='output'):
        """渲染帧序列"""
        os.makedirs(output_dir, exist_ok=True)
        frames = []
        for i in range(total_frames):
            frame = self.render(lesson=lesson, frame=i)
            path = os.path.join(output_dir, f'frame_{i:04d}.png')
            frame.save(path)
            frames.append(path)
        return frames
