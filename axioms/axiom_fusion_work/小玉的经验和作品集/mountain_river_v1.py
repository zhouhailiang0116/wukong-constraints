#!/usr/bin/env python3
"""
山河图 v1 - 地形绘制动画
特点：山脉轮廓渐变 + 河流流动 + 云雾飘动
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

class MountainRiver:
    """山河图 - 地形绘制"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 14
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "mountain_river_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 山脉参数
        self.mountains = [
            {"height": 300, "peaks": 3, "color": (60, 80, 100), "y_offset": 400},
            {"height": 250, "peaks": 4, "color": (80, 100, 120), "y_offset": 450},
            {"height": 200, "peaks": 5, "color": (100, 120, 140), "y_offset": 500},
        ]
        
        # 云朵参数
        random.seed(50)
        self.clouds = [(random.randint(-100, self.width+100), 
                        random.randint(100, 300),
                        random.randint(60, 120)) for _ in range(8)]
    
    def generate_mountain_path(self, base_y, height, peaks, t):
        """生成山脉轮廓"""
        points = [(0, base_y)]
        
        segment_width = self.width // peaks
        
        for i in range(peaks):
            # 山峰位置
            peak_x = (i + 0.5) * segment_width
            peak_y = base_y - height * (0.7 + 0.3 * math.sin(t * 0.5 + i))
            
            # 左坡
            left_x = i * segment_width
            points.append((left_x, base_y))
            points.append((peak_x - segment_width * 0.3, peak_y + height * 0.2))
            points.append((peak_x, peak_y))
            
            # 右坡
            right_x = (i + 1) * segment_width
            points.append((peak_x + segment_width * 0.3, peak_y + height * 0.2))
            points.append((right_x, base_y))
        
        points.append((self.width, base_y))
        return points
    
    def draw_mountains(self, draw, t):
        """绘制多层山脉"""
        for i, m in enumerate(self.mountains):
            # 逐渐显现
            appear_t = i * 0.15
            if t < appear_t:
                continue
            
            progress = min(1, (t - appear_t) / 0.2)
            alpha = int(255 * progress)
            
            points = self.generate_mountain_path(
                m["y_offset"], 
                m["height"] * progress, 
                m["peaks"], 
                t
            )
            
            # 绘制填充
            color = tuple(int(c * progress) for c in m["color"])
            draw.polygon(points, fill=color)
    
    def draw_river(self, draw, t):
        """绘制流动河流"""
        # 河流路径（贝塞尔曲线简化）
        river_points = []
        for y in range(600, self.height, 20):
            x = self.width // 2 + int(math.sin((y + t * 100) * 0.02) * 100)
            river_points.append((x, y))
        
        # 绘制河流（渐变宽度）
        for i, (x, y) in enumerate(river_points[:-1]):
            next_x, next_y = river_points[i + 1]
            width = 20 + i * 2
            
            # 水流动画（波纹）
            wave = math.sin(t * 5 + i * 0.5) * 5
            
            draw.ellipse(
                [x - width + wave, y - 10, x + width + wave, y + 10],
                fill=(100, 150, 200, 180)
            )
    
    def draw_clouds(self, draw, t):
        """绘制飘动云朵"""
        for i, (base_x, base_y, size) in enumerate(self.clouds):
            # 云朵飘动
            x = int((base_x + t * 30) % (self.width + 200) - 100)
            
            # 云朵由多个圆组成
            cloud_color = (255, 255, 255, 150)
            
            for dx, dy, s in [(0, 0, 1), (-20, 5, 0.8), (20, 5, 0.8), (-10, -10, 0.6), (10, -10, 0.6)]:
                cx = x + dx
                cy = base_y + dy + math.sin(t * 2 + i) * 5
                r = int(size * s)
                
                draw.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], 
                            fill=(255, 255, 255))
    
    def draw_sun_or_moon(self, draw, t):
        """绘制太阳或月亮"""
        # 位置动画
        x = int(self.width * 0.8)
        y = int(150 + math.sin(t * 0.5) * 30)
        
        # 太阳
        r = 40
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 200, 100))
        
        # 光芒
        for i in range(12):
            angle = i * 30 + t * 30
            rad = math.radians(angle)
            x1 = x + int(math.cos(rad) * 50)
            y1 = y + int(math.sin(rad) * 50)
            x2 = x + int(math.cos(rad) * 70)
            y2 = y + int(math.sin(rad) * 70)
            draw.line([(x1, y1), (x2, y2)], fill=(255, 220, 150), width=2)
    
    def draw_text(self, draw, t):
        """绘制文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 32)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        # 标题
        if t > 0.1:
            text = "山河图"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 50), text, fill=(50, 50, 50), font=font)
        
        if t > 0.7:
            text = "山高水长"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 900), text, fill=(80, 80, 80), font=font_small)
            
            text2 = "岁月静好"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 960), text2, fill=(80, 80, 80), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 天空渐变背景
        img = Image.new("RGB", (self.width, self.height), (200, 220, 240))
        draw = ImageDraw.Draw(img)
        
        # 天空渐变
        for y in range(400):
            progress = y / 400
            r = int(200 - progress * 80)
            g = int(220 - progress * 60)
            b = int(240 - progress * 40)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # 绘制元素
        self.draw_sun_or_moon(draw, t)
        self.draw_clouds(draw, t)
        self.draw_mountains(draw, t)
        self.draw_river(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "mountain_river_narration.mp3")
        
        narration = (
            "山河图，第十夜。"
            "远山如黛，层峦叠嶂。"
            "河流蜿蜒，奔流不息。"
            "云雾缭绕，变幻莫测。"
            "山高水长，岁月静好。"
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
        print("山河图 v1 - 地形绘制动画")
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
        
        output_path = os.path.join(self.output_dir, "mountain_river.mp4")
        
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
    creator = MountainRiver()
    creator.create_video()
