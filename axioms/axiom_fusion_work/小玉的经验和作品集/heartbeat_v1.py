#!/usr/bin/env python3
"""
心跳节律 v1 - 心电图动画
特点：心电图跳动 + 心脏轮廓 + 脉动粒子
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

class Heartbeat:
    """心跳节律 - 心电图动画"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 10
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "heartbeat_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.center_x = self.width // 2
        self.center_y = self.height // 2 - 100
    
    def generate_ecg_wave(self, t):
        """生成心电图波形"""
        points = []
        
        # 心电图特征（一个完整心跳周期约0.8秒）
        cycle = (t * 1.2) % 1  # 1.2 Hz ≈ 72 bpm
        
        for i in range(self.width):
            # 归一化位置
            x_t = i / self.width
            
            # 基线
            y = self.center_y + 100
            
            # P波（小幅上升）
            if 0.0 < x_t < 0.15:
                local_t = (x_t - 0.0) / 0.15
                y -= 20 * math.sin(local_t * math.pi)
            
            # QRS波群（大幅尖峰）
            elif 0.2 < x_t < 0.35:
                local_t = (x_t - 0.2) / 0.15
                # Q波（小下降）
                if local_t < 0.2:
                    y += 30 * math.sin(local_t / 0.2 * math.pi)
                # R波（大上升）
                elif local_t < 0.5:
                    r_t = (local_t - 0.2) / 0.3
                    y -= 150 * math.sin(r_t * math.pi)
                # S波（下降）
                else:
                    s_t = (local_t - 0.5) / 0.5
                    y += 40 * math.sin(s_t * math.pi)
            
            # T波（圆滑上升）
            elif 0.45 < x_t < 0.65:
                local_t = (x_t - 0.45) / 0.2
                y -= 40 * math.sin(local_t * math.pi)
            
            # 添加时间偏移（滚动效果）
            x = i
            y += int(math.sin(t * 10 + i * 0.1) * 2)  # 轻微抖动
            
            points.append((x, y))
        
        return points
    
    def draw_ecg_line(self, draw, t):
        """绘制心电图线"""
        points = self.generate_ecg_wave(t)
        
        # 绘制线条
        for i in range(len(points) - 1):
            x1, y1 = points[i]
            x2, y2 = points[i + 1]
            
            # 颜色渐变（从左到右）
            progress = i / len(points)
            green = int(150 + 100 * progress)
            
            draw.line([(x1, y1), (x2, y2)], 
                     fill=(50, green, 100), width=3)
        
        # 当前点高亮
        highlight_x = int((t * 1.2 % 1) * self.width)
        if 0 <= highlight_x < len(points):
            hx, hy = points[highlight_x]
            draw.ellipse([hx - 6, hy - 6, hx + 6, hy + 6],
                        fill=(255, 100, 100))
    
    def draw_heart_outline(self, draw, t):
        """绘制心脏轮廓"""
        # 心脏参数方程
        scale = 80 + 10 * math.sin(t * 5)  # 脉动
        
        points = []
        for i in range(100):
            angle = i * 2 * math.pi / 100
            
            # 心脏形状
            x = 16 * math.sin(angle) ** 3
            y = -(13 * math.cos(angle) - 5 * math.cos(2 * angle) -
                  2 * math.cos(3 * angle) - math.cos(4 * angle))
            
            px = self.center_x + int(x * scale / 16)
            py = self.center_y - 250 + int(y * scale / 16)
            
            points.append((px, py))
        
        # 绘制心脏轮廓
        draw.polygon(points, outline=(200, 50, 50), width=3)
        
        # 填充（半透明红色）
        draw.polygon(points, fill=(255, 100, 100, 50))
    
    def draw_pulse_particles(self, draw, t):
        """绘制脉动粒子"""
        # 从心脏发出的粒子
        for i in range(12):
            angle = i * 30 + t * 60
            
            # 脉动半径
            r = 100 + 50 * math.sin(t * 5 + i)
            
            x = self.center_x + int(math.cos(math.radians(angle)) * r)
            y = self.center_y - 250 + int(math.sin(math.radians(angle)) * r)
            
            size = 3 + int(2 * math.sin(t * 8 + i))
            
            draw.ellipse([x - size, y - size, x + size, y + size],
                        fill=(255, 150, 150, 180))
    
    def draw_grid(self, draw):
        """绘制背景网格（心电图纸）"""
        # 小格
        for i in range(0, self.width, 20):
            draw.line([(i, 300), (i, 900)], fill=(200, 220, 200), width=1)
        
        for i in range(300, 900, 20):
            draw.line([(0, i), (self.width, i)], fill=(200, 220, 200), width=1)
        
        # 大格
        for i in range(0, self.width, 100):
            draw.line([(i, 300), (i, 900)], fill=(150, 180, 150), width=2)
        
        for i in range(300, 900, 100):
            draw.line([(0, i), (self.width, i)], fill=(150, 180, 150), width=2)
    
    def draw_bpm_indicator(self, draw, t):
        """绘制心率指示器"""
        try:
            font = ImageFont.truetype("msyh.ttc", 64)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        # BPM 数值
        bpm = 72 + int(math.sin(t * 2) * 3)  # 轻微波动
        
        # 数值脉动
        scale = 1 + 0.05 * math.sin(t * 5)
        
        text = f"{bpm}"
        bbox = draw.textbbox((0, 0), text, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        
        draw.text((x, 750), text, fill=(200, 50, 50), font=font)
        draw.text((x + 100, 780), "BPM", fill=(100, 100, 100), font=font_small)
    
    def draw_text(self, draw, t):
        """绘制文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font = ImageFont.load_default()
            font_small = font
        
        if t > 0.1:
            text = "心跳节律"
            bbox = draw.textbbox((0, 0), text, font=font)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 50), text, fill=(150, 50, 50), font=font)
        
        if t > 0.5:
            text = "每一次跳动"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 950), text, fill=(150, 100, 100), font=font_small)
            
            text2 = "都是生命的证明"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 1000), text2, fill=(150, 100, 100), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 浅绿背景（心电图纸）
        img = Image.new("RGB", (self.width, self.height), (240, 250, 240))
        draw = ImageDraw.Draw(img)
        
        # 绘制元素
        self.draw_grid(draw)
        self.draw_heart_outline(draw, t)
        self.draw_pulse_particles(draw, t)
        self.draw_ecg_line(draw, t)
        self.draw_bpm_indicator(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "heartbeat_narration.mp3")
        
        narration = (
            "心跳节律，第十四个夜。"
            "咚咚，咚咚。"
            "每一次跳动，都是生命的证明。"
            "P波、QRS波、T波。"
            "心电图的曲线，记录着生命的节奏。"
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
        print("心跳节律 v1 - 心电图动画")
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
        
        output_path = os.path.join(self.output_dir, "heartbeat.mp4")
        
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
    creator = Heartbeat()
    creator.create_video()
