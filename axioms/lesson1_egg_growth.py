# -*- coding: utf-8 -*-
"""
第一课：鸡蛋的生长约束
验证公理一：形态源于生长约束

椭球参数：
- a=55 (x轴，短轴)
- b=80 (y轴，长轴=主轴)
- 主轴沿y方向（竖直向上）

验证：计算主轴方向，与预期方向对比，偏差<=10度
"""
import numpy as np
from PIL import Image, ImageDraw
import math

def generate_egg_points_2d(a=55, b=80, center=(200,300), tilt_deg=0):
    """生成2D椭圆点云，tilt_deg控制主轴倾斜角度"""
    points = []
    cx, cy = center
    rad = np.radians(tilt_deg)
    cos_t, sin_t = np.cos(rad), np.sin(rad)
    for theta in np.linspace(0, 2*np.pi, 200):
        x = a * np.cos(theta)  # a=短轴(水平)
        y = b * np.sin(theta)  # b=长轴(竖直)
        # 旋转椭圆
        x_rot = x * cos_t - y * sin_t
        y_rot = x * sin_t + y * cos_t
        points.append((cx + x_rot, cy + y_rot))
    return np.array(points)

def compute_major_axis(points):
    """PCA找主轴方向"""
    mean = np.mean(points, axis=0)
    centered = points - mean
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eig(cov)
    major_idx = np.argmax(eigvals)
    axis = eigvecs[:, major_idx]
    return axis, mean

def angle_between(v1, v2):
    """向量夹角（度），返回0-90（取较小的那一侧）"""
    dot = np.dot(v1, v2)
    norm = np.linalg.norm(v1) * np.linalg.norm(v2)
    angle = np.degrees(np.arccos(np.clip(dot/norm, -1, 1)))
    return min(angle, 180 - angle)

def draw_ellipse_and_axis(points, axis, center, tilt_deg):
    """绘制椭圆+主轴"""
    img = Image.new('RGB', (400, 600), (240,240,240))
    draw = ImageDraw.Draw(img)
    for p in points[::2]:
        x, y = int(p[0]), int(p[1])
        if 0 <= x < 400 and 0 <= y < 600:
            draw.ellipse((x-1, y-1, x+1, y+1), fill=(60,60,60))
    cx, cy = center
    ax_len = 120
    # 计算轴端点
    end_x = cx + axis[0] * ax_len
    end_y = cy + axis[1] * ax_len
    # 主轴（红色）
    draw.line((int(cx), int(cy), int(end_x), int(end_y)), fill='red', width=3)
    draw.line((int(cx), int(cy), int(cx-axis[0]*ax_len), int(cy-axis[1]*ax_len)), fill='red', width=3)
    # 期望轴：竖直向上（0, -1）
    draw.line((int(cx), int(cy), int(cx), int(cy-ax_len)), fill='blue', width=2)
    draw.line((int(cx), int(cy), int(cx), int(cy+ax_len)), fill='blue', width=2)
    # 标注角度
    tilt_str = "tilt=%d deg" % tilt_deg
    draw.text((10, 10), tilt_str, fill='black')
    return img

def main():
    print("=" * 50)
    print("Lesson 1: Egg Growth Constraint (Axiom 1)")
    print("Egg: a=%d(short)=x, b=%d(long)=y" % (55, 80))
    print("Expected axis: [0, -1] = vertical up")
    print("=" * 50)
    
    tests = [
        ("Tilt 0 deg", 0, True),
        ("Tilt 5 deg", 5, True),
        ("Tilt 10 deg", 10, True),
        ("Tilt 15 deg", 15, False),
        ("Tilt 30 deg", 30, False),
    ]
    
    all_passed = True
    for desc, tilt, should_pass in tests:
        print("\n[%s]" % desc)
        points = generate_egg_points_2d(tilt_deg=tilt)
        axis, center = compute_major_axis(points)
        # 期望方向：竖直向上
        expected = np.array([0, -1])
        angle = angle_between(axis, expected)
        print("Computed axis: [%.4f, %.4f]" % (axis[0], axis[1]))
        print("Angle from expected (vertical): %.2f deg" % angle)
        
        img = draw_ellipse_and_axis(points, axis, (200,300), tilt)
        img.save("C:/Users/Public/lesson1_egg_%d.png" % tilt)
        
        passed = angle <= 10
        status = "PASS" if passed else "FAIL"
        match = "CORRECT" if passed == should_pass else "WRONG"
        print("Result: %s [%s expected %s]" % (status, match, "PASS" if should_pass else "FAIL"))
        if passed != should_pass:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("All tests correct!")
    else:
        print("Some tests have wrong expectations - check logic")
    print("=" * 50)

if __name__ == "__main__":
    main()
