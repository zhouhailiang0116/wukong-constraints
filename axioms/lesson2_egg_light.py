# -*- coding: utf-8 -*-
"""
第二课：鸡蛋的光影约束
基于椭球体点云，计算法线，应用兰伯特漫反射光照。
光源方向可调，验证高光/暗部随光源移动。
公理二：体积源于光影约束
"""
import numpy as np
from PIL import Image, ImageDraw
import math

def generate_egg_with_normals(a=80, b=55, c=55, center=(200,300), tilt_deg=0):
    """生成椭球体表面点及其法线"""
    points = []
    normals = []
    cx, cy = center
    rad = np.radians(tilt_deg)
    cos_t, sin_t = np.cos(rad), np.sin(rad)
    for theta in np.linspace(0, np.pi, 40):
        for phi in np.linspace(0, 2*np.pi, 80):
            x = a * math.sin(theta) * math.cos(phi)
            y = b * math.sin(theta) * math.sin(phi)
            z = c * math.cos(theta)
            # 椭球法线
            nx = x / (a*a)
            ny = y / (b*b)
            nz = z / (c*c)
            n_len = math.sqrt(nx*nx + ny*ny + nz*nz)
            if n_len > 0:
                nx, ny, nz = nx/n_len, ny/n_len, nz/n_len
            # 旋转点和法线
            x_r = x * cos_t - z * sin_t
            z_r = x * sin_t + z * cos_t
            nx_r = nx * cos_t - nz * sin_t
            nz_r = nx * sin_t + nz * cos_t
            px = cx + x_r
            py = cy + y
            points.append((px, py, z_r))
            normals.append((nx_r, ny, nz_r))
    return points, normals

def render_egg(light_dir, tilt_deg, output_path):
    """渲染鸡蛋"""
    w, h = 400, 600
    img = Image.new('RGB', (w, h), (80,80,80))
    draw = ImageDraw.Draw(img)
    points, normals = generate_egg_with_normals(tilt_deg=tilt_deg)
    # 归一化光源
    lx, ly, lz = light_dir
    l_len = math.sqrt(lx*lx + ly*ly + lz*lz)
    lx, ly, lz = lx/l_len, ly/l_len, lz/l_len
    ambient = 0.3
    base = (240, 200, 120)  # 暖黄
    for (x, y, z), (nx, ny, nz) in zip(points, normals):
        if 0 <= x < w and 0 <= y < h:
            diff = max(0, nx*lx + ny*ly + nz*lz)
            I = ambient + (1-ambient) * diff
            r = max(0, min(255, int(base[0]*I)))
            g = max(0, min(255, int(base[1]*I)))
            b = max(0, min(255, int(base[2]*I)))
            draw.point((int(x), int(y)), fill=(r,g,b))
    img.save(output_path)
    print("Saved: %s" % output_path)

def main():
    print("=" * 50)
    print("Lesson 2: Egg Light Constraint (Axiom 2)")
    print("=" * 50)
    # Test 1: left light source
    print("\n[Test 1] Light from LEFT top")
    render_egg((-0.5, -0.8, 0.3), 0, "C:/Users/Public/lesson2_egg_left.png")
    # Test 2: right light source
    print("\n[Test 2] Light from RIGHT top")
    render_egg((0.5, -0.8, 0.3), 0, "C:/Users/Public/lesson2_egg_right.png")
    # Test 3: tilted egg with left light
    print("\n[Test 3] Tilted egg (15 deg) + LEFT light")
    render_egg((-0.5, -0.8, 0.3), 15, "C:/Users/Public/lesson2_egg_tilt15_left.png")
    # Test 4: tilted egg with right light
    print("\n[Test 4] Tilted egg (15 deg) + RIGHT light")
    render_egg((0.5, -0.8, 0.3), 15, "C:/Users/Public/lesson2_egg_tilt15_right.png")
    # Test 5: bottom light
    print("\n[Test 5] Light from BELOW")
    render_egg((0, 0.8, 0.3), 0, "C:/Users/Public/lesson2_egg_bottom.png")
    print("\n" + "=" * 50)
    print("Compare images:")
    print("- Left vs Right: highlight should move")
    print("- Tilted: lighting follows object rotation")
    print("- Bottom: bottom-lit vs top-lit")
    print("PASS if lighting direction is correct")
    print("=" * 50)

if __name__ == "__main__":
    main()
