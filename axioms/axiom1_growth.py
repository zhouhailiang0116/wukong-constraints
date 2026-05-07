# -*- coding: utf-8 -*-
"""
公理一验证：生长轴偏差检测
生成一个圆锥，计算其主轴方向，与竖直轴比较。
"""
import numpy as np
from PIL import Image, ImageDraw
import math

def generate_cone_points(radius=80, height=200, center=(200,300)):
    points = []
    cx, cy = center
    for y in range(int(cy - height/2), int(cy + height/2), 5):
        t = (y - (cy - height/2)) / height
        r = radius * (1 - t)
        for angle in np.linspace(0, 2*np.pi, 20):
            x = cx + r * math.cos(angle)
            z = r * math.sin(angle)
            points.append((x, y, z))
    return points

def compute_growth_axis(points):
    pts = np.array(points)
    mean = np.mean(pts, axis=0)
    centered = pts - mean
    cov = np.cov(centered.T)
    eigvals, eigvecs = np.linalg.eig(cov)
    axis = eigvecs[:, np.argmax(eigvals)]
    return axis

def angle_between(v1, v2):
    dot = np.dot(v1, v2)
    norm = np.linalg.norm(v1) * np.linalg.norm(v2)
    return np.degrees(np.arccos(np.clip(dot/norm, -1, 1)))

def visualize_axis(image, points, axis, center):
    draw = ImageDraw.Draw(image)
    for p in points[::10]:
        x, y, _ = p
        draw.ellipse((x-1, y-1, x+1, y+1), fill='black')
    cx, cy, cz = center
    end_x = cx + axis[0] * 150
    end_y = cy + axis[1] * 150
    draw.line((cx, cy, end_x, end_y), fill='red', width=3)
    draw.line((cx, cy, cx, cy - 150), fill='blue', width=2)
    return image

def main():
    points = generate_cone_points()
    axis = compute_growth_axis(points)
    center = (200, 300, 0)
    angle = min(angle_between(axis, (0, -1, 0)), angle_between(axis, (0, 1, 0)))
    print(f"主轴方向: {axis}, 偏离竖直角度: {angle:.2f}")
    img = Image.new('RGB', (400, 600), (240,240,240))
    img = visualize_axis(img, points, axis, center)
    img.save("C:/Users/Public/axiom1_growth_axis.png")
    print("保存为 axiom1_growth_axis.png")
    if angle > 15:
        print("FAIL: 违反公理一：生长轴偏差过大")
    else:
        print("PASS: 符合公理一")

if __name__ == "__main__":
    main()
