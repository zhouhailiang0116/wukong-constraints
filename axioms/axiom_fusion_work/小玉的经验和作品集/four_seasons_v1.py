#!/usr/bin/env python3
"""
四季流转 v1 - 时间轴渐变动画
特点：春夏秋冬色彩变化 + 季节元素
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

class FourSeasons:
    """四季流转 - 时间渐变"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 16  # 16秒，每季4秒
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "four_seasons_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 季节配色
        self.seasons = {
            "spring": {
                "bg": (255, 220, 230),  # 粉
                "accent": (255, 150, 180),
                "particles": [(255, 182, 193), (255, 192, 203), (255, 160, 180)],
                "name": "春"
            },
            "summer": {
                "bg": (135, 206, 235),  # 蓝
                "accent": (0, 150, 200),
                "particles": [(144, 238, 144), (34, 139, 34), (50, 205, 50)],
                "name": "夏"
            },
            "autumn": {
                "bg": (255, 200, 100),  # 橙
                "accent": (200, 100, 50),
                "particles": [(255, 140, 0), (255, 165, 0), (210, 105, 30)],
                "name": "秋"
            },
            "winter": {
                "bg": (240, 248, 255),  # 白
                "accent": (100, 149, 237),
                "particles": [(255, 255, 255), (200, 220, 255), (176, 224, 230)],
                "name": "冬"
            }
        }
    
    def get_current_season(self, t):
        """根据时间获取当前季节"""
        if t < 0.25:
            return "spring", t / 0.25
        elif t < 0.5:
            return "summer", (t - 0.25) / 0.25
        elif t < 0.75:
            return "autumn", (t - 0.5) / 0.25
        else:
            return "winter", (t - 0.75) / 0.25
    
    def interpolate_color(self, c1, c2, t):
        """颜色插值"""
        return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
    
    def draw_spring_elements(self, draw, t, progress):
        """春天：花瓣飘落"""
        random.seed(10)
        for i in range(40):
            x = random.randint(0, self.width)
            base_y = random.randint(-100, self.height)
            y = int((base_y + t * 800) % (self.height + 200) - 100)
            
            # 花瓣旋转
            angle = t * 2 + i
            size = random.randint(8, 15)
            
            color = random.choice(self.seasons["spring"]["particles"])
            draw.ellipse([x-size, y-size//2, x+size, y+size//2], fill=color)
    
    def draw_summer_elements(self, draw, t, progress):
        """夏天：阳光与绿叶"""
        # 太阳
        sun_x, sun_y = 360, 200
        sun_r = int(60 + math.sin(t * 5) * 10)
        draw.ellipse([sun_x-sun_r, sun_y-sun_r, sun_x+sun_r, sun_y+sun_r], 
                    fill=(255, 220, 0))
        
        # 光线
        for i in range(12):
            angle = i * 30 + t * 50
            rad = math.radians(angle)
            x1 = sun_x + int(math.cos(rad) * 80)
            y1 = sun_y + int(math.sin(rad) * 80)
            x2 = sun_x + int(math.cos(rad) * 120)
            y2 = sun_y + int(math.sin(rad) * 120)
            draw.line([(x1, y1), (x2, y2)], fill=(255, 200, 50), width=3)
        
        # 绿叶
        random.seed(20)
        for i in range(30):
            x = random.randint(50, self.width-50)
            y = random.randint(400, self.height-100)
            size = random.randint(10, 25)
            color = random.choice(self.seasons["summer"]["particles"])
            draw.ellipse([x-size, y-size//2, x+size, y+size//2], fill=color)
    
    def draw_autumn_elements(self, draw, t, progress):
        """秋天：落叶飘零"""
        random.seed(30)
        for i in range(50):
            x = random.randint(0, self.width)
            base_y = random.randint(-50, self.height)
            
            # 飘落+左右摆动
            fall_speed = 200 + random.randint(0, 100)
            sway = math.sin(t * 3 + i) * 50
            
            y = int((base_y + t * fall_speed) % (self.height + 150) - 50)
            x = int(x + sway)
            
            size = random.randint(10, 20)
            color = random.choice(self.seasons["autumn"]["particles"])
            
            # 叶子形状（简化椭圆）
            draw.ellipse([x-size, y-size//2, x+size, y+size//2], fill=color)
    
    def draw_winter_elements(self, draw, t, progress):
        """冬天：雪花飘落"""
        random.seed(40)
        for i in range(60):
            x = random.randint(0, self.width)
            base_y = random.randint(-100, self.height)
            
            # 缓慢飘落
            y = int((base_y + t * 300) % (self.height + 150) - 50)
            
            # 左右漂移
            x = int(x + math.sin(t * 2 + i) * 30)
            
            size = random.randint(3, 10)
            color = random.choice(self.seasons["winter"]["particles"])
            
            # 雪花形状（六角形简化为圆形+点）
            draw.ellipse([x-size, y-size, x+size, y+size], fill=color)
            
            if size > 6:
                # 添加十字
                draw.line([(x-size*2, y), (x+size*2, y)], fill=color, width=1)
                draw.line([(x, y-size*2), (x, y+size*2)], fill=color, width=1)
    
    def draw_season_transition(self, draw, t):
        """绘制季节转换"""
        season_name, progress = self.get_current_season(t)
        season = self.seasons[season_name]
        
        # 背景
        draw.rectangle([0, 0, self.width, self.height], fill=season["bg"])
        
        # 绘制季节元素
        if season_name == "spring":
            self.draw_spring_elements(draw, t, progress)
        elif season_name == "summer":
            self.draw_summer_elements(draw, t, progress)
        elif season_name == "autumn":
            self.draw_autumn_elements(draw, t, progress)
        else:
            self.draw_winter_elements(draw, t, progress)
    
    def draw_text(self, draw, t):
        """绘制文字"""
        season_name, progress = self.get_current_season(t)
        season = self.seasons[season_name]
        
        try:
            font_large = ImageFont.truetype("msyh.ttc", 72)
            font_small = ImageFont.truetype("msyh.ttc", 36)
        except:
            font_large = ImageFont.load_default()
            font_small = font_large
        
        # 季节名称
        text = season["name"]
        bbox = draw.textbbox((0, 0), text, font=font_large)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, 100), text, fill=season["accent"], font=font_large)
        
        # 标题
        if t > 0.9:
            text = "四季流转"
            bbox = draw.textbbox((0, 0), text, font=font_large)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 500), text, fill=(80, 80, 80), font=font_large)
            
            text2 = "生生不息"
            bbox = draw.textbbox((0, 0), text2, font=font_small)
            x = (self.width - (bbox[2] - bbox[0])) // 2
            draw.text((x, 620), text2, fill=(100, 100, 100), font=font_small)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames
        
        img = Image.new("RGB", (self.width, self.height), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        self.draw_season_transition(draw, t)
        self.draw_text(draw, t)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "four_seasons_narration.mp3")
        
        narration = (
            "春，万物复苏，花瓣飘落。"
            "夏，阳光灿烂，绿叶成荫。"
            "秋，落叶纷飞，金黄满地。"
            "冬，雪花飘零，宁静致远。"
            "四季流转，生生不息。"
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
        print("四季流转 v1 - 时间渐变动画")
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
        
        output_path = os.path.join(self.output_dir, "four_seasons.mp4")
        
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
    creator = FourSeasons()
    creator.create_video()
