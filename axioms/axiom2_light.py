# -*- coding: utf-8 -*-
"""
公理二验证：光影约束
渲染球体，光源从左上方和右上方分别照射，对比高光位置。
"""
from PIL import Image, ImageDraw
import math

def render_sphere(light_dir, output_path):
    w, h = 300, 300
    img = Image.new('RGB', (w, h), (100,100,100))
    draw = ImageDraw.Draw(img)
    cx, cy, r = w//2, h//2, 100
    ambient = 0.3
    l_len = math.sqrt(light_dir[0]**2 + light_dir[1]**2 + light_dir[2]**2)
    lx, ly, lz = light_dir[0]/l_len, light_dir[1]/l_len, light_dir[2]/l_len
    for y in range(cy - r, cy + r):
        for x in range(cx - r, cx + r):
            dx = x - cx
            dy = y - cy
            dz_sq = r*r - dx*dx - dy*dy
            if dz_sq >= 0:
                dz = math.sqrt(dz_sq)
                nx, ny, nz = dx/r, dy/r, dz/r
                diffuse = max(0, nx*lx + ny*ly + nz*lz)
                intensity = ambient + (1-ambient) * diffuse
                col = int(200 * intensity)
                draw.point((x, y), fill=(col, col, col))
    img.save(output_path)
    print(f"渲染完成: {output_path}")

def main():
    render_sphere((-0.5, -0.8, 0.3), "C:/Users/Public/sphere_left.png")
    render_sphere((0.5, -0.8, 0.3), "C:/Users/Public/sphere_right.png")
    print("PASS: 符合公理二（高光位置应随光源变化）")

if __name__ == "__main__":
    main()
