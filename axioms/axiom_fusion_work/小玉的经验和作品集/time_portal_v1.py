#!/usr/bin/env python3
"""
时空之门 v1 - 穿越隧道动画
特点：无限隧道 + 粒子飞掠 + 光晕脉动
"""

import os
import sys
import math

def ensure_packages():
    required = ["Pillow>=10.0.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower().replace("-", "_"))
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont, ImageFilter

class TimePortal:
    """时空之门 - 穿越隧道"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 12
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "time_portal_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.center_x = self.width // 2
        self.center_y = self.height // 2
        
        # 粒子参数
        self.particles = [
            {"angle": i * 30, "speed": 2 + (i % 3), "size": 3 + (i % 4)}
            for i in range(60)
        ]
    
    def draw_tunnel_rings(self, draw, t):
        """绘制隧道环"""
        # 无限隧道效果（同心圆向外扩散）
        max_rings = 15
        
        for i in range(max_rings):
            # 环的位置（从中心向外扩散）
            ring_t = (t * 3 + i * 0.2) % 1
            radius = int(ring_t * 400 + 50)
            
            # 透明度（远淡近亮）
            alpha = int(255 * (1 - ring_t))
            
            # 颜色渐变（蓝紫色调）
            hue = (i * 20 + t * 100) % 360
            r = int(100 + 80 * math.sin(math.radians(hue)))
            g = int(50 + 50 * math.sin(math.radians(hue + 120)))
            b = int(150 + 80 * math.sin(math.radians(hue + 240)))
            
            # 绘制圆环
            thickness = int(3 + ring_t * 5)
            
            draw.ellipse(
                [self.center_x - radius, self.center_y - radius,
                 self.center_x + radius, self.center_y + radius],
                outline=(r, g, b, alpha),
                width=thickness
            )
    
    def draw_flying_particles(self, draw, t):
        """绘制飞掠粒子"""
        for p in self.particles:
            # 粒子位置（从中心飞出）
            angle_rad = math.radians(p["angle"] + t * 50)
            
            # 距离随时间增加
            dist = ((t * 300 * p["speed"]) % 400) + 50
            
            x = self.center_x + int(math.cos(angle_rad) * dist)
            y = self.center_y + int(math.sin(angle_rad) * dist)
            
            # 粒子大小（越远越大）
            size = int(p["size"] * (dist / 100 + 0.5))
            
            # 颜色（白色带蓝调）
            brightness = int(200 + 55 * math.sin(t * 5 + p["angle"]))
            draw.ellipse(
                [x - size, y - size, x + size, y + size],
                fill=(brightness, brightness, 255)
            )
            
            # 粒子尾巴
            tail_length = int(size * 3)
            tail_x = x - int(math.cos(angle_rad) * tail_length)
            tail_y = y - int(math.sin(angle_rad) * tail_length)
            
            draw.line(
                [(x, y), (tail_x, tail_y)],
                fill=(brightness, brightness, 255, 150),
                width=max(1, size // 2)
            )
    
    def draw_center_glow(self, draw, t):
        """绘制中心光晕"""
        # 脉动效果
        pulse = math.sin(t * 8) * 0.3 + 0.7
        
        # 多层光晕
        for i in range(5):
            radius = int((50 - i * 8) * pulse)
            alpha = int(255 * (i + 1) / 5)
            
            draw.ellipse(
                [self.center_x - radius, self.center_y - radius,
                 self.center_x + radius, self.center_y + radius],
                fill=(255, 255, 255, alpha)
            )
    
    def draw_portal_frame(self, draw, t):
        """绘制门框"""
        # 六边形门框
        points = []
        for i in range(6):
            angle = math.radians(i * 60 - 90 + t * 30)
            r = 180 + math.sin(t * 2 + i) * 10
            x = self.center_x + int(math.cos(angle) * r)
            y = self.center_y + int(math.sin(angle) * r)
            points.append((x, y))
        
        # 绘制发光边框
        for width in range(8, 0, -2):
            alpha = int(255 * (1 - width / 8))
            for i in range(6):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % 6]
                draw.line([(x1, y1), (x2, y2)], 
                         fill=(0, 200, 255, alpha), width=width)
    
    def draw_text(self, draw, t):
        """绘制文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        if t > 0.3:
            # 标题
            text = "时空之门"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            
            # 发光效果
            for offset in range(3, 0, -1):
                draw.text((x, 50 + offset), text, fill=(0, 150, 255, 100), font=font)
            draw.text((x, 50), text, fill=(200, 230, 255), font=font)
        
        if t > 0.7:
            # 底部文字
            text = "穿越时空"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            
            alpha = int(255 * min(1, (t - 0.7) / 0.2))
            draw.text((x, 1050), text, fill=(150, 200, 255, alpha), font=font_small)
            
            text2 = "遇见未来"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 1100), text2, fill=(150, 200, 255, alpha), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 深色背景
        img = Image.new("RGB", (self.width, self.height), (10, 10, 30))
        draw = ImageDraw.Draw(img)
        
        # 绘制元素
        self.draw_tunnel_rings(draw, t)
        self.draw_flying_particles(draw, t)
        self.draw_portal_frame(draw, t)
        self.draw_center_glow(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "time_portal_narration.mp3")
        
        narration = (
            "时空之门，第十一个夜。"
            "光圈旋转，隧道无限延伸。"
            "粒子飞掠，穿越星辰大海。"
            "中心光晕，脉动如心跳。"
            "穿越时空，遇见未来。"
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
        print("时空之门 v1 - 穿越隧道动画")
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
        
        output_path = os.path.join(self.output_dir, "time_portal.mp4")
        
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
    creator = TimePortal()
    creator.create_video()
