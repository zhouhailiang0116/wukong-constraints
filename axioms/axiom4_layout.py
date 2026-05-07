# -*- coding: utf-8 -*-
"""
公理四验证：布局约束
计算视觉权重差异比、眼动覆盖率、留白占比。
"""
import math
from PIL import Image, ImageDraw

def compute_visual_weight(bbox, font_size=16):
    area = (bbox[2]-bbox[0]) * (bbox[3]-bbox[1])
    log_area = math.log(area+1)
    font_norm = min(1.0, font_size/72)
    return 0.6*log_area + 0.4*font_norm

def main():
    elements = [
        {'id':'title', 'bbox':(100,100,500,180), 'font_size':48},
        {'id':'body', 'bbox':(100,200,700,500), 'font_size':16},
        {'id':'cta', 'bbox':(300,550,500,600), 'font_size':24}
    ]
    weights = [compute_visual_weight(e['bbox'], e['font_size']) for e in elements]
    ratio = max(weights) / min(weights)
    print(f"权重: {[f'{w:.2f}' for w in weights]}, 比值: {ratio:.2f}")
    weight_pass = ratio >= 2
    print(f"{'PASS' if weight_pass else 'FAIL'}: 权重差异 {'达标' if weight_pass else '不足'}")
    
    img = Image.new('RGB', (800,600), (255,255,255))
    draw = ImageDraw.Draw(img)
    for e in elements:
        draw.rectangle(e['bbox'], fill='black')
    content_pixels = sum(
        1 for x in range(800) for y in range(600)
        if img.getpixel((x,y)) != (255,255,255)
    )
    whitespace_ratio = 1 - content_pixels / (800*600)
    print(f"留白占比: {whitespace_ratio:.1%}")
    ws_pass = 0.30 <= whitespace_ratio <= 0.40
    print(f"{'PASS' if ws_pass else 'FAIL'}: 留白 {'合理' if ws_pass else '不合理'}")
    print("PASS: 符合公理四" if weight_pass and ws_pass else "FAIL: 违反公理四")

if __name__ == "__main__":
    main()
