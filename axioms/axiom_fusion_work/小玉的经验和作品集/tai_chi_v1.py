#!/usr/bin/env python3
"""
太极之舞 v1 - 阴阳旋转动画
特点：太极图旋转 + 阴阳粒子 + 流动环绕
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

from PIL import Image, ImageDraw, ImageFont

class TaiChi:
    """太极之舞 - 阴阳旋转"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 12
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "tai_chi_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.center_x = self.width // 2
        self.center_y = self.height // 2 - 50
        self.radius = 200
    
    def draw_taiji(self, draw, t):
        """绘制太极图"""
        # 旋转角度
        rotation = t * 360 * 2  # 每秒两圈
        
        # 外圆
        draw.ellipse(
            [self.center_x - self.radius, self.center_y - self.radius,
             self.center_x + self.radius, self.center_y + self.radius],
            outline=(50, 50, 50), width=3
        )
        
        # 阴阳两半
        # 白色半圆（阳）
        draw.pieslice(
            [self.center_x - self.radius, self.center_y - self.radius,
             self.center_x + self.radius, self.center_y + self.radius],
            start=rotation, end=rotation + 180,
            fill=(240, 240, 240)
        )
        
        # 黑色半圆（阴）
        draw.pieslice(
            [self.center_x - self.radius, self.center_y - self.radius,
             self.center_x + self.radius, self.center_y + self.radius],
            start=rotation + 180, end=rotation + 360,
            fill=(30, 30, 30)
        )
        
        # 小圆（阴阳鱼眼）
        # 计算鱼眼位置
        eye_offset = self.radius // 2
        angle_rad = math.radians(rotation + 90)
        
        # 白色区域的黑眼
        white_eye_x = self.center_x + int(math.cos(angle_rad) * eye_offset)
        white_eye_y = self.center_y + int(math.sin(angle_rad) * eye_offset)
        draw.ellipse(
            [white_eye_x - 25, white_eye_y - 25,
             white_eye_x + 25, white_eye_y + 25],
            fill=(30, 30, 30)
        )
        
        # 黑色区域的白眼
        black_eye_x = self.center_x - int(math.cos(angle_rad) * eye_offset)
        black_eye_y = self.center_y - int(math.sin(angle_rad) * eye_offset)
        draw.ellipse(
            [black_eye_x - 25, black_eye_y - 25,
             black_eye_x + 25, black_eye_y + 25],
            fill=(240, 240, 240)
        )
    
    def draw_particles(self, draw, t):
        """绘制环绕粒子"""
        # 阳粒子（白色）
        for i in range(8):
            angle = math.radians(i * 45 + t * 180)
            r = self.radius + 50 + math.sin(t * 3 + i) * 20
            
            x = self.center_x + int(math.cos(angle) * r)
            y = self.center_y + int(math.sin(angle) * r)
            
            size = 5 + int(math.sin(t * 5 + i) * 2)
            
            draw.ellipse([x - size, y - size, x + size, y + size],
                        fill=(255, 255, 240, 200))
        
        # 阴粒子（黑色）
        for i in range(8):
            angle = math.radians(i * 45 + 22.5 + t * 180)
            r = self.radius + 80 + math.cos(t * 2 + i) * 15
            
            x = self.center_x + int(math.cos(angle) * r)
            y = self.center_y + int(math.sin(angle) * r)
            
            size = 4 + int(math.cos(t * 4 + i) * 2)
            
            draw.ellipse([x - size, y - size, x + size, y + size],
                        fill=(60, 60, 60, 180))
    
    def draw_flow_lines(self, draw, t):
        """绘制流动线条"""
        # 环绕太极的流动线条
        for i in range(4):
            # 线条起点和终点
            start_angle = math.radians(i * 90 + t * 100)
            end_angle = math.radians(i * 90 + 45 + t * 100)
            
            r1 = self.radius + 30
            r2 = self.radius + 100
            
            points = []
            for j in range(20):
                progress = j / 19
                angle = start_angle + (end_angle - start_angle) * progress
                r = r1 + (r2 - r1) * math.sin(progress * math.pi)
                
                x = self.center_x + int(math.cos(angle) * r)
                y = self.center_y + int(math.sin(angle) * r)
                points.append((x, y))
            
            # 绘制曲线
            for j in range(len(points) - 1):
                alpha = int(100 + 100 * math.sin(j / len(points) * math.pi))
                draw.line([points[j], points[j + 1]],
                         fill=(100, 100, 100, alpha), width=2)
    
    def draw_yin_yang_symbols(self, draw, t):
        """绘制阴阳符号装饰"""
        try:
            font = ImageFont.truetype("msyh.ttc", 36)
        except:
            font = ImageFont.load_default()
        
        # 四角装饰
        positions = [(100, 150), (620, 150), (100, 950), (620, 950)]
        symbols = ["☰", "☱", "☲", "☳"]  # 八卦符号（简化）
        
        for i, (x, y) in enumerate(positions):
            # 脉动效果
            scale = 1 + math.sin(t * 3 + i) * 0.1
            alpha = int(150 + 50 * math.sin(t * 2 + i))
            
            draw.text((x - 18, y - 18), symbols[i], 
                     fill=(80, 80, 80, alpha), font=font)
    
    def draw_text(self, draw, t):
        """绘制文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        if t > 0.1:
            text = "太极之舞"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 50), text, fill=(50, 50, 50), font=font)
        
        if t > 0.6:
            text = "阴阳相生"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 900), text, fill=(80, 80, 80), font=font_small)
            
            text2 = "万物化生"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 950), text2, fill=(80, 80, 80), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 浅灰背景
        img = Image.new("RGB", (self.width, self.height), (220, 220, 220))
        draw = ImageDraw.Draw(img)
        
        # 绘制元素
        self.draw_flow_lines(draw, t)
        self.draw_taiji(draw, t)
        self.draw_particles(draw, t)
        self.draw_yin_yang_symbols(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "tai_chi_narration.mp3")
        
        narration = (
            "太极之舞，第十三个夜。"
            "阴阳相生，黑白交融。"
            "太极旋转，生生不息。"
            "阴中有阳，阳中有阴。"
            "阴阳相生，万物化生。"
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
        print("太极之舞 v1 - 阴阳旋转动画")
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
        
        output_path = os.path.join(self.output_dir, "tai_chi.mp4")
        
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
    creator = TaiChi()
    creator.create_video()
