#!/usr/bin/env python3
"""
分形艺术 v1 - 曼德勃罗集
特点：无限缩放的自相似图形，数学之美
适合：艺术视频、冥想背景、数学教育
"""

import os
import sys
import math

def ensure_packages():
    required = ["Pillow>=10.0.0", "numpy>=1.24.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower())
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont
import numpy as np

class MandelbrotFractal:
    """曼德勃罗集分形艺术"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.duration = 12
        self.total_frames = self.fps * self.duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "mandelbrot_fractal_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 曼德勃罗集参数
        self.max_iterations = 100
        
        # 缩放动画参数
        self.zoom_start = 1.0
        self.zoom_end = 1000.0
        self.center_x = -0.7435669
        self.center_y = 0.1314023
        
        # 颜色映射
        self.color_palettes = [
            self._palette_fire(),
            self._palette_ocean(),
            self._palette_aurora(),
            self._palette_cosmic(),
        ]
        self.current_palette = 0
    
    def _palette_fire(self):
        """火焰配色"""
        palette = []
        for i in range(256):
            if i < 64:
                r = i * 4
                g = 0
                b = 0
            elif i < 128:
                r = 255
                g = (i - 64) * 4
                b = 0
            elif i < 192:
                r = 255
                g = 255
                b = (i - 128) * 4
            else:
                r = 255
                g = 255
                b = 255
            palette.append((r, g, b))
        return palette
    
    def _palette_ocean(self):
        """海洋配色"""
        palette = []
        for i in range(256):
            if i < 64:
                r = 0
                g = i * 2
                b = i * 4
            elif i < 128:
                r = 0
                g = 128 + (i - 64) * 2
                b = 255
            elif i < 192:
                r = (i - 128) * 4
                g = 255
                b = 255 - (i - 128) * 2
            else:
                r = 255
                g = 255
                b = 255
            palette.append((r, g, b))
        return palette
    
    def _palette_aurora(self):
        """极光配色"""
        palette = []
        for i in range(256):
            if i < 64:
                r = 0
                g = i * 4
                b = i * 2
            elif i < 128:
                r = (i - 64) * 2
                g = 255
                b = 128 - (i - 64)
            elif i < 192:
                r = 128 + (i - 128) * 2
                g = 255
                b = (i - 128) * 4
            else:
                r = 255
                g = 255
                b = 255
            palette.append((r, g, b))
        return palette
    
    def _palette_cosmic(self):
        """宇宙配色"""
        palette = []
        for i in range(256):
            if i < 64:
                r = i * 2
                g = 0
                b = i * 4
            elif i < 128:
                r = 128 + (i - 64) * 2
                g = (i - 64) * 2
                b = 255
            elif i < 192:
                r = 255
                g = 128 + (i - 128) * 2
                b = 255 - (i - 128) * 2
            else:
                r = 255
                g = 255
                b = 255
            palette.append((r, g, b))
        return palette
    
    def mandelbrot(self, c, max_iter):
        """计算曼德勃罗集"""
        z = 0
        for n in range(max_iter):
            if abs(z) > 2:
                return n
            z = z * z + c
        return max_iter
    
    def render_frame(self, frame_num):
        """渲染单帧"""
        # 计算当前缩放级别
        progress = frame_num / self.total_frames
        zoom = self.zoom_start * (self.zoom_end / self.zoom_start) ** progress
        
        # 切换配色方案
        palette_idx = int(progress * len(self.color_palettes)) % len(self.color_palettes)
        palette = self.color_palettes[palette_idx]
        
        # 计算视口范围
        scale = 3.0 / zoom
        x_min = self.center_x - scale * self.width / self.height / 2
        x_max = self.center_x + scale * self.width / self.height / 2
        y_min = self.center_y - scale / 2
        y_max = self.center_y + scale / 2
        
        # 创建图像
        img = Image.new("RGB", (self.width, self.height))
        
        # 渲染曼德勃罗集
        for py in range(self.height):
            for px in range(self.width):
                x = x_min + (x_max - x_min) * px / self.width
                y = y_min + (y_max - y_min) * py / self.height
                
                c = complex(x, y)
                m = self.mandelbrot(c, self.max_iterations)
                
                if m == self.max_iterations:
                    color = (0, 0, 0)
                else:
                    # 平滑着色
                    smooth = m + 1 - math.log(math.log(abs(c) + 1)) / math.log(2)
                    color_idx = int(smooth * 10) % 256
                    color = palette[color_idx]
                
                img.putpixel((px, py), color)
        
        return img
    
    def create_frame_fast(self, frame_num):
        """快速渲染（使用 numpy）"""
        progress = frame_num / self.total_frames
        zoom = self.zoom_start * (self.zoom_end / self.zoom_start) ** progress
        
        palette_idx = int(progress * len(self.color_palettes)) % len(self.color_palettes)
        palette = self.color_palettes[palette_idx]
        
        scale = 3.0 / zoom
        x_min = self.center_x - scale * self.width / self.height / 2
        x_max = self.center_x + scale * self.width / self.height / 2
        y_min = self.center_y - scale / 2
        y_max = self.center_y + scale / 2
        
        # 使用 numpy 加速
        x = np.linspace(x_min, x_max, self.width)
        y = np.linspace(y_min, y_max, self.height)
        X, Y = np.meshgrid(x, y)
        C = X + 1j * Y
        
        Z = np.zeros_like(C)
        M = np.zeros(C.shape, dtype=int)
        
        for i in range(self.max_iterations):
            mask = np.abs(Z) <= 2
            Z[mask] = Z[mask] ** 2 + C[mask]
            M[mask] = i
        
        # 着色
        M_normalized = M / self.max_iterations
        
        # 创建图像
        img_array = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        
        for i in range(256):
            mask = (M_normalized >= i / 256) & (M_normalized < (i + 1) / 256)
            if mask.any():
                color = palette[i]
                img_array[mask] = color
        
        # 黑色内部
        img_array[M == self.max_iterations] = [0, 0, 0]
        
        return Image.fromarray(img_array, "RGB")
    
    def create_video(self):
        """创建视频"""
        print("=" * 60)
        print("分形艺术 v1 - 曼德勃罗集")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"\n[1/2] 生成 {self.total_frames} 帧...")
        print(f"  缩放: {self.zoom_start:.1f}x → {self.zoom_end:.1f}x")
        print(f"  中心: ({self.center_x}, {self.center_y})")
        
        for i in range(self.total_frames):
            frame = self.create_frame_fast(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 24 == 0:
                progress = i / self.total_frames * 100
                print(f"  进度: {i}/{self.total_frames} ({progress:.0f}%)")
        
        print("  帧生成完成")
        
        print("\n[2/2] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "mandelbrot_fractal.mp4")
        
        cmd = ["ffmpeg", "-y",
               "-framerate", str(self.fps),
               "-i", os.path.join(frames_dir, "frame_%04d.png"),
               "-c:v", "libx264", "-pix_fmt", "yuv420p",
               "-t", str(self.duration),
               output_path]
        
        subprocess.run(cmd, capture_output=True)
        print(f"  视频保存: {output_path}")
        
        import shutil
        shutil.rmtree(frames_dir)
        
        print("\n" + "=" * 60)
        print("创作完成！")
        print("=" * 60)
        
        os.startfile(output_path)

if __name__ == "__main__":
    creator = MandelbrotFractal()
    creator.create_video()
