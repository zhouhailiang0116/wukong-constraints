#!/usr/bin/env python3
"""
星空之路 v1 - 粒子运动轨迹动画
特点：流星划过 + 星座连线 + 动态路径
"""

import os
import sys
import math
import random

# 动态安装依赖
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

class StarPath:
    """星空之路 - 动态粒子轨迹"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 12  # 12秒
        self.total_frames = self.fps * self.audio_duration  # 288帧
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "star_path_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 预生成星星位置
        random.seed(42)
        self.stars = [(random.randint(50, self.width-50), 
                       random.randint(100, self.height-200),
                       random.uniform(0.5, 2)) for _ in range(80)]
        
        # 流星轨迹
        self.meteors = [
            {"start": (100, 150), "end": (400, 600), "time": 0.1},
            {"start": (600, 200), "end": (200, 700), "time": 0.3},
            {"start": (350, 100), "end": (450, 800), "time": 0.5},
        ]
    
    def draw_starry_sky(self, draw, t):
        """绘制星空背景"""
        # 深蓝到黑色渐变
        for y in range(self.height):
            progress = y / self.height
            r = int(5 + progress * 10)
            g = int(10 + progress * 20)
            b = int(40 + progress * 30)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # 绘制星星（闪烁效果）
        for x, y, size in self.stars:
            # 闪烁
            twinkle = math.sin(t * 10 + x + y) * 0.3 + 0.7
            brightness = int(200 * twinkle)
            r = brightness + random.randint(-20, 20)
            g = brightness + random.randint(-20, 20)
            b = int(brightness * 1.2)
            
            s = int(size * (1 + math.sin(t * 5 + x) * 0.3))
            draw.ellipse([x-s, y-s, x+s, y+s], fill=(r, g, b))
    
    def draw_meteor(self, draw, start, end, progress):
        """绘制流星"""
        if progress < 0 or progress > 1:
            return
        
        # 计算当前位置
        x = int(start[0] + (end[0] - start[0]) * progress)
        y = int(start[1] + (end[1] - start[1]) * progress)
        
        # 绘制尾巴（渐变）
        tail_length = 80
        for i in range(tail_length):
            tail_progress = max(0, progress - i * 0.005)
            tx = int(start[0] + (end[0] - start[0]) * tail_progress)
            ty = int(start[1] + (end[1] - start[1]) * tail_progress)
            
            alpha = int(255 * (1 - i / tail_length))
            size = int(4 * (1 - i / tail_length))
            
            draw.ellipse([tx-size, ty-size, tx+size, ty+size], 
                        fill=(255, 255, 200 + int(55 * i / tail_length)))
        
        # 绘制流星头
        draw.ellipse([x-6, y-6, x+6, y+6], fill=(255, 255, 255))
    
    def draw_constellation(self, draw, t):
        """绘制星座连线"""
        # 北斗七星
        points = [
            (150, 400), (200, 380), (260, 390), (320, 370),
            (380, 350), (420, 300), (450, 250)
        ]
        
        # 逐渐连线
        visible_points = int(len(points) * min(1, t / 0.5))
        
        if visible_points > 1:
            # 绘制连线
            for i in range(visible_points - 1):
                draw.line([points[i], points[i+1]], fill=(100, 150, 255), width=2)
            
            # 绘制星点
            for i, (x, y) in enumerate(points[:visible_points]):
                glow = int(5 + math.sin(t * 3 + i) * 2)
                draw.ellipse([x-glow, y-glow, x+glow, y+glow], fill=(200, 220, 255))
    
    def draw_text_with_glow(self, draw, text, y, t, appear_time):
        """绘制发光文字"""
        if t < appear_time:
            return
        
        try:
            font = ImageFont.truetype("msyh.ttc", 42)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        
        # 发光效果
        for offset in range(3, 0, -1):
            alpha = int(100 / offset)
            draw.text((x, y), text, fill=(100, 150, 255), font=font)
        
        draw.text((x, y), text, fill=(255, 255, 255), font=font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 创建背景
        img = Image.new("RGB", (self.width, self.height), (5, 10, 40))
        draw = ImageDraw.Draw(img)
        
        # 绘制星空
        self.draw_starry_sky(draw, t)
        
        # 绘制流星
        for meteor in self.meteors:
            start_time = meteor["time"]
            duration = 0.15
            if start_time <= t <= start_time + duration:
                progress = (t - start_time) / duration
                self.draw_meteor(draw, meteor["start"], meteor["end"], progress)
        
        # 绘制星座
        self.draw_constellation(draw, t)
        
        # 绘制文字
        self.draw_text_with_glow(draw, "星空之路", 150, t, 0.05)
        self.draw_text_with_glow(draw, "第十夜", 220, t, 0.08)
        self.draw_text_with_glow(draw, "北斗七星", 600, t, 0.4)
        self.draw_text_with_glow(draw, "指引方向", 700, t, 0.7)
        self.draw_text_with_glow(draw, "照亮前路", 800, t, 0.85)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "star_path_narration.mp3")
        
        narration = (
            "星空之路，第十夜。"
            "流星划过天际，留下光的轨迹。"
            "北斗七星，指引方向。"
            "照亮前路，走向远方。"
        )
        
        try:
            import edge_tts
            import asyncio
            
            async def gen():
                communicate = edge_tts.Communicate(narration, "zh-CN-XiaoxiaoNeural")
                await communicate.save(audio_path)
            
            asyncio.run(gen())
            return audio_path
        except Exception as e:
            print(f"音频生成失败: {e}")
            return None
    
    def create_video(self):
        """创建视频"""
        print("=" * 60)
        print("星空之路 v1 - 粒子轨迹动画")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        # 1. 生成帧
        print(f"\n[1/3] 生成 {self.total_frames} 帧...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 60 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        # 2. 生成音频
        print("\n[2/3] 生成音频...")
        audio_path = self.generate_audio()
        
        # 3. 合成视频
        print("\n[3/3] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "star_path.mp4")
        
        if audio_path:
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(self.fps),
                "-i", os.path.join(frames_dir, "frame_%04d.png"),
                "-i", audio_path,
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-t", str(self.audio_duration),
                output_path
            ]
        else:
            cmd = [
                "ffmpeg", "-y",
                "-framerate", str(self.fps),
                "-i", os.path.join(frames_dir, "frame_%04d.png"),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-t", str(self.audio_duration),
                output_path
            ]
        
        subprocess.run(cmd, capture_output=True)
        print(f"  视频保存: {output_path}")
        
        # 清理帧
        import shutil
        shutil.rmtree(frames_dir)
        
        print("\n" + "=" * 60)
        print("创作完成！")
        print("=" * 60)
        
        os.startfile(output_path)

if __name__ == "__main__":
    creator = StarPath()
    creator.create_video()
