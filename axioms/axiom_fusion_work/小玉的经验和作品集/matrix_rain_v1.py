#!/usr/bin/env python3
"""
数字雨 v1 - 矩阵风格动画
特点：下落字符 + 发光效果 + 密集矩阵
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

from PIL import Image, ImageDraw, ImageFont, ImageFilter

class MatrixRain:
    """数字雨 - 矩阵风格"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 10
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "matrix_rain_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 数字雨参数
        self.columns = 36
        self.column_width = self.width // self.columns
        
        # 每列的下落状态
        random.seed(42)
        self.drops = [{
            "y": random.randint(-500, 0),
            "speed": random.uniform(0.3, 0.8),
            "chars": [random.choice("01アイウエオカキクケコ") for _ in range(30)]
        } for _ in range(self.columns)]
    
    def draw_matrix_rain(self, draw, t):
        """绘制数字雨"""
        for col, drop in enumerate(self.drops):
            x = col * self.column_width
            
            # 当前列的 y 位置
            base_y = drop["y"] + t * 1000 * drop["speed"]
            
            # 绘制该列的字符
            for i, char in enumerate(drop["chars"]):
                y = int(base_y - i * 25) % (self.height + 200) - 100
                
                if y < 0 or y > self.height:
                    continue
                
                # 透明度（头部亮，尾部渐暗）
                if i == 0:
                    color = (200, 255, 200)  # 头部亮绿
                else:
                    alpha = max(0, 255 - i * 20)
                    green = int(150 + (255 - i * 10))
                    color = (0, min(255, green), 0)
                
                try:
                    font = ImageFont.truetype("msyh.ttc", 18)
                except:
                    font = ImageFont.load_default()
                
                draw.text((x, y), char, fill=color, font=font)
    
    def draw_glowing_text(self, draw, t):
        """绘制发光文字"""
        try:
            font_large = ImageFont.truetype("msyh.ttc", 72)
            font = ImageFont.truetype("msyh.ttc", 48)
            font_small = ImageFont.truetype("msyh.ttc", 28)
        except:
            font_large = ImageFont.load_default()
            font = font_large
            font_small = font_large
        
        # 中央发光文字
        if t > 0.2:
            text = "数字雨"
            bbox = draw.textbbox((0, 0), text, font=font_large)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            y = self.height // 2 - 100
            
            # 发光效果（多层绘制）
            for offset in range(5, 0, -1):
                glow_green = int(100 + offset * 30)
                draw.text((x, y), text, fill=(0, glow_green, 0), font=font_large)
            
            draw.text((x, y), text, fill=(200, 255, 200), font=font_large)
        
        if t > 0.6:
            text = "数字世界"
            bbox = draw.textbbox((0, 0), text, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            y = self.height // 2 + 50
            
            draw.text((x, y), text, fill=(100, 200, 100), font=font_small)
            
            text2 = "万物皆数"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            y = self.height // 2 + 100
            
            draw.text((x, y), text2, fill=(100, 200, 100), font=font_small)
    
    def draw_scanning_line(self, draw, t):
        """绘制扫描线"""
        # 水平扫描线
        y = int((t * 300) % self.height)
        
        for i in range(3):
            alpha = 255 - i * 80
            draw.line([(0, y + i), (self.width, y + i)],
                     fill=(0, 255, 100, alpha), width=2)
    
    def draw_corner_text(self, draw, t):
        """绘制角落装饰文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 14)
        except:
            font = ImageFont.load_default()
        
        # 左上角
        for i in range(5):
            text = "".join(random.choices("01", k=20))
            draw.text((10, 10 + i * 18), text, fill=(0, 100, 0), font=font)
        
        # 右下角
        for i in range(5):
            text = "".join(random.choices("01", k=20))
            draw.text((10, self.height - 100 + i * 18), text, fill=(0, 100, 0), font=font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        # 深黑背景
        img = Image.new("RGB", (self.width, self.height), (0, 10, 0))
        draw = ImageDraw.Draw(img)
        
        # 绘制元素
        self.draw_matrix_rain(draw, t)
        self.draw_scanning_line(draw, t)
        self.draw_corner_text(draw, t)
        self.draw_glowing_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "matrix_rain_narration.mp3")
        
        narration = (
            "数字雨，第十五个夜。"
            "零和一，构成一切。"
            "从混沌到秩序，从虚无到存在。"
            "万物皆数，数生万物。"
            "欢迎来到，数字世界。"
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
        print("数字雨 v1 - 矩阵风格动画")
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
        
        output_path = os.path.join(self.output_dir, "matrix_rain.mp4")
        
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
    creator = MatrixRain()
    creator.create_video()
