#!/usr/bin/env python3
"""
生命之树 v1 - 生长动画
特点：树干生长 + 枝条分支 + 叶子绽放 + 花朵盛开
"""

import os
import sys
import math
import random

def ensure_packages():
    required = ["Pillow>=10.0.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower().replace("-", "_"))
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont

class LifeTree:
    """生命之树 - 生长动画"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 15
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "life_tree_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 树的参数
        self.trunk_height = 400
        self.branch_angle = 30
        self.max_depth = 4
        
        # 叶子参数
        random.seed(42)
        self.leaves = [(random.randint(100, 620), random.randint(300, 700), 
                        random.choice([(100, 180, 100), (120, 200, 80), (80, 160, 80)]))
                       for _ in range(80)]
        
        # 花朵参数
        self.flowers = [(random.randint(150, 570), random.randint(350, 650))
                        for _ in range(20)]
    
    def draw_branch(self, draw, x, y, angle, length, depth, t):
        """递归绘制树枝"""
        if depth > self.max_depth or length < 10:
            return
        
        # 计算终点
        end_x = x + int(math.cos(math.radians(angle)) * length)
        end_y = y - int(math.sin(math.radians(angle)) * length)
        
        # 根据深度调整颜色
        brown_shade = 80 + depth * 20
        color = (brown_shade, brown_shade - 20, brown_shade - 40)
        
        # 线宽随深度递减
        width = max(1, 8 - depth * 2)
        
        draw.line([(x, y), (end_x, end_y)], fill=color, width=width)
        
        # 绘制分支
        if length > 20:
            # 左分支
            self.draw_branch(draw, end_x, end_y, 
                           angle + self.branch_angle + random.randint(-10, 10),
                           length * 0.7, depth + 1, t)
            # 右分支
            self.draw_branch(draw, end_x, end_y,
                           angle - self.branch_angle + random.randint(-10, 10),
                           length * 0.7, depth + 1, t)
    
    def draw_tree(self, draw, t):
        """绘制树"""
        # 树干显现
        trunk_progress = min(1, t * 3)
        trunk_height = int(self.trunk_height * trunk_progress)
        
        # 主干
        trunk_bottom = self.height - 100
        trunk_top = trunk_bottom - trunk_height
        
        # 树干渐变
        for i in range(trunk_height):
            y = trunk_bottom - i
            shade = 60 + int(i * 0.05)
            draw.line([(self.width//2 - 15, y), (self.width//2 + 15, y)],
                     fill=(shade, shade - 20, shade - 40))
        
        # 树枝生长
        if t > 0.3:
            branch_progress = min(1, (t - 0.3) * 2)
            branch_length = 80 * branch_progress
            
            if branch_length > 10:
                random.seed(42)  # 保持一致
                self.draw_branch(draw, self.width//2, trunk_top, 90, 
                               branch_length, 0, t)
                self.draw_branch(draw, self.width//2, trunk_top - 50, 
                               90 + random.randint(20, 40), 
                               branch_length * 0.8, 1, t)
                self.draw_branch(draw, self.width//2, trunk_top - 50,
                               90 - random.randint(20, 40),
                               branch_length * 0.8, 1, t)
    
    def draw_leaves(self, draw, t):
        """绘制叶子"""
        if t < 0.5:
            return
        
        leaf_progress = min(1, (t - 0.5) * 3)
        num_leaves = int(len(self.leaves) * leaf_progress)
        
        for i in range(num_leaves):
            x, y, color = self.leaves[i]
            
            # 叶子大小动画
            size = int(8 + math.sin(t * 5 + i) * 2)
            
            # 叶子形状（椭圆）
            draw.ellipse([x - size, y - size * 0.6, x + size, y + size * 0.6],
                        fill=color)
    
    def draw_flowers(self, draw, t):
        """绘制花朵"""
        if t < 0.7:
            return
        
        flower_progress = min(1, (t - 0.7) * 5)
        num_flowers = int(len(self.flowers) * flower_progress)
        
        for i in range(num_flowers):
            x, y = self.flowers[i]
            
            # 花朵盛开动画
            petal_size = int(6 + math.sin(t * 3 + i) * 2)
            
            # 花瓣
            for j in range(5):
                angle = math.radians(j * 72 + t * 50)
                px = x + int(math.cos(angle) * petal_size * 1.5)
                py = y + int(math.sin(angle) * petal_size * 1.5)
                
                draw.ellipse([px - petal_size, py - petal_size,
                             px + petal_size, py + petal_size],
                            fill=(255, 180, 200))
            
            # 花心
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 220, 100))
    
    def draw_ground(self, draw, t):
        """绘制地面"""
        ground_y = self.height - 100
        
        # 草地渐变
        for y in range(ground_y, self.height):
            progress = (y - ground_y) / 100
            g = int(100 + progress * 50)
            draw.line([(0, y), (self.width, y)], fill=(50, g, 50))
        
        # 小草
        if t > 0.2:
            random.seed(123)
            for i in range(30):
                x = random.randint(0, self.width)
                grass_height = int(20 + random.randint(0, 20) * min(1, (t - 0.2) * 5))
                
                # 草叶弯曲
                wave = math.sin(t * 2 + i) * 5
                
                draw.line([(x, ground_y), (x + wave, ground_y - grass_height)],
                         fill=(60, 140, 60), width=2)
    
    def draw_sun(self, draw, t):
        """绘制太阳"""
        x, y = 580, 100
        r = 35
        
        # 太阳升起动画
        sun_y = int(y + 50 * (1 - min(1, t * 2)))
        
        # 光晕
        for i in range(3):
            glow_r = r + i * 15
            alpha = 255 - i * 50
            draw.ellipse([x - glow_r, sun_y - glow_r, 
                         x + glow_r, sun_y + glow_r],
                        fill=(255, 220, 100, alpha))
        
        # 太阳本体
        draw.ellipse([x - r, sun_y - r, x + r, sun_y + r], fill=(255, 200, 50))
    
    def draw_text(self, draw, t):
        """绘制文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        if t > 0.2:
            text = "生命之树"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 50), text, fill=(60, 100, 60), font=font)
        
        if t > 0.8:
            text = "向下扎根，向上生长"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 1000), text, fill=(80, 120, 80), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 天空渐变背景
        img = Image.new("RGB", (self.width, self.height), (200, 230, 255))
        draw = ImageDraw.Draw(img)
        
        # 天空渐变
        for y in range(400):
            progress = y / 400
            r = int(200 - progress * 50)
            g = int(230 - progress * 30)
            b = int(255 - progress * 20)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # 绘制元素
        self.draw_sun(draw, t)
        self.draw_ground(draw, t)
        self.draw_tree(draw, t)
        self.draw_leaves(draw, t)
        self.draw_flowers(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "life_tree_narration.mp3")
        
        narration = (
            "生命之树，第十二个夜。"
            "从一颗种子开始，向下扎根。"
            "树干向上生长，枝条向四周延伸。"
            "叶子绽放，呼吸阳光。"
            "花朵盛开，迎接春天。"
            "向下扎根，向上生长。"
        )
        
        try:
            import edge_tts
            import asyncio
            
            async def gen():
                communicate = edge_tts.Communicate(narration, "zh-CN-XiaoxiaoNeural")
                await communicate.save(audio_path)
            
            asyncio.run(gen())
            return audio_path
        except:
            return None
    
    def create_video(self):
        """创建视频"""
        print("=" * 60)
        print("生命之树 v1 - 生长动画")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"\n[1/3] 生成 {self.total_frames} 帧...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 60 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        print("\n[2/3] 生成音频...")
        audio_path = self.generate_audio()
        
        print("\n[3/3] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "life_tree.mp4")
        
        if audio_path:
            cmd = ["ffmpeg", "-y",
                   "-framerate", str(self.fps),
                   "-i", os.path.join(frames_dir, "frame_%04d.png"),
                   "-i", audio_path,
                   "-c:v", "libx264", "-pix_fmt", "yuv420p",
                   "-c:a", "aac",
                   "-t", str(self.audio_duration),
                   output_path]
        else:
            cmd = ["ffmpeg", "-y",
                   "-framerate", str(self.fps),
                   "-i", os.path.join(frames_dir, "frame_%04d.png"),
                   "-c:v", "libx264", "-pix_fmt", "yuv420p",
                   "-t", str(self.audio_duration),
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
    creator = LifeTree()
    creator.create_video()
