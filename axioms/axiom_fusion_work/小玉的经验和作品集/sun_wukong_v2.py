#!/usr/bin/env python3
"""
孙悟空 v2 - 动画电影级别
升级点：
1. 更精细的造型（轮廓线、阴影、高光）
2. 更丰富的动画（呼吸、毛发飘动、眨眼、微表情）
3. 更真实的材质（金属光泽、毛发质感、布料褶皱）
4. 更细腻的色彩（渐变、光影、环境光）
5. 更流畅的动画（30fps、缓动曲线）
"""

import os
import sys
import math
import random

def ensure_packages():
    required = ["Pillow>=10.0.0", "numpy>=1.24.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower())
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

class SunWukongV2:
    """孙悟空 v2 - 动画电影级别"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 30
        self.duration = 15
        self.total_frames = self.fps * self.duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "sun_wukong_v2")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.center_x = self.width // 2
        self.center_y = self.height // 2 - 50
        
        self.blink_timer = 0
        self.next_blink = random.uniform(2, 4)
        self.blink_duration = 0.12
        
        self.staff_angle = 0
        self.staff_swing = 0
        self.breath_phase = 0
        
    def draw_background(self, img, t):
        """绘制背景 - 天宫云海（多层视差）"""
        draw = ImageDraw.Draw(img)
        
        # 天空渐变
        for y in range(self.height):
            progress = y / self.height
            r = int(255 - progress * 80 + math.sin(t * 0.2) * 10)
            g = int(200 - progress * 100 + math.sin(t * 0.3) * 15)
            b = int(150 - progress * 50 + math.sin(t * 0.4) * 20)
            draw.line([(0, y), (self.width, y)], fill=(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))))
        
        # 太阳光晕
        sun_x = self.width // 2
        sun_y = 150
        sun_radius = 80 + int(math.sin(t * 2) * 5)
        for r in range(sun_radius + 50, sun_radius - 10, -5):
            alpha = int(255 * (1 - (r - sun_radius + 10) / 60))
            color = (255, min(255, 200 + alpha // 3), min(255, 100 + alpha // 2))
            draw.ellipse([sun_x - r, sun_y - r, sun_x + r, sun_y + r], fill=color)
        
        # 远山
        for i, (y, color, amp) in enumerate([(500, (180, 190, 210), 80), (550, (160, 170, 190), 60), (600, (140, 150, 170), 40)]):
            points = [(0, self.height)]
            for x in range(0, self.width + 50, 50):
                peak_y = y + int(math.sin(x * 0.02 + t * 0.1) * amp)
                points.append((x, peak_y))
            points.append((self.width, self.height))
            draw.polygon(points, fill=color)
        
        # 云海（5层视差）
        for layer_idx, (y, speed, alpha, size) in enumerate([(850, 0.1, 255, 1.0), (900, 0.15, 220, 1.1), (950, 0.2, 180, 1.2), (1000, 0.25, 150, 1.3), (1050, 0.3, 120, 1.4)]):
            for i in range(10):
                cx = (i * 100 + t * speed * 100) % (self.width + 200) - 100
                cy = y + int(math.sin(t * 0.5 + i * 0.7) * 30)
                for j in range(5):
                    ox = cx + j * 25 - 50
                    oy = cy + int(math.sin(j * 1.2) * 8)
                    draw.ellipse([ox - int(40 * size), oy - int(20 * size), ox + int(40 * size), oy + int(20 * size)], fill=(255, 255, 255))
    
    def draw_body(self, draw, t):
        """绘制身体（多层渐变 + 阴影 + 高光）"""
        cx, cy = self.center_x, self.center_y + 180
        breath = math.sin(t * 1.5) * 3
        
        # 披风（3层渐变）
        cape_outer = [(cx - 130 + breath, cy - 90), (cx - 200, cy + 220), (cx - 110, cy + 270), (cx + 20, cy + 200), (cx + 110, cy + 270), (cx + 200, cy + 220), (cx + 130 - breath, cy - 90)]
        draw.polygon(cape_outer, fill=(220, 60, 60))
        
        draw.polygon([(cx - 120, cy - 70), (cx - 170, cy + 180), (cx - 90, cy + 220), (cx + 90, cy + 220), (cx + 170, cy + 180), (cx + 120, cy - 70)], fill=(200, 50, 50))
        draw.polygon([(cx - 100, cy - 50), (cx - 140, cy + 150), (cx, cy + 160), (cx + 140, cy + 150), (cx + 100, cy - 50)], fill=(180, 40, 40))
        draw.polygon([(cx - 90, cy - 30), (cx - 120, cy + 130), (cx, cy + 150), (cx + 120, cy + 130), (cx + 90, cy - 30)], fill=(255, 200, 50))
        
        # 身体
        draw.polygon([(cx - 65 + breath, cy - 45), (cx - 85, cy + 110), (cx - 65, cy + 190), (cx + 65, cy + 190), (cx + 85, cy + 110), (cx + 65 - breath, cy - 45)], fill=(235, 200, 80))
        draw.polygon([(cx - 60, cy - 30), (cx - 70, cy + 80), (cx - 50, cy + 150), (cx + 50, cy + 150), (cx + 70, cy + 80), (cx + 60, cy - 30)], fill=(200, 170, 60))
        
        # 虎皮裙
        draw.polygon([(cx - 75, cy + 85), (cx - 100, cy + 200), (cx + 100, cy + 200), (cx + 75, cy + 85)], fill=(255, 180, 50))
        for i in range(6):
            y = cy + 110 + i * 20
            wave = math.sin(t * 0.5 + i) * 5
            draw.line([(cx - 65 + i * 8, y + wave), (cx - 20, y + wave + 3)], fill=(50, 40, 30), width=4)
            draw.line([(cx + 20, y + wave + 3), (cx + 65 - i * 8, y + wave)], fill=(50, 40, 30), width=4)
    
    def draw_head(self, draw, t, frame_num):
        """绘制头部（多层渐变 + 毛发纹理）"""
        cx, cy = self.center_x, self.center_y
        
        # 阴影
        draw.ellipse([cx - 95 + 5, cy - 105 + 5, cx + 95 + 5, cy + 85 + 5], fill=(150, 120, 50))
        # 脸型多层
        draw.ellipse([cx - 95, cy - 105, cx + 95, cy + 85], fill=(220, 185, 70))
        draw.ellipse([cx - 85, cy - 95, cx + 85, cy + 75], fill=(235, 200, 85))
        draw.ellipse([cx - 70, cy - 75, cx + 70, cy + 55], fill=(255, 235, 190))
        draw.ellipse([cx - 50, cy - 60, cx + 50, cy + 30], fill=(255, 245, 210))
        
        # 毛发纹理
        for i in range(40):
            angle = (i / 40) * math.pi * 2
            r = 90 + random.randint(-8, 8)
            x = cx + int(r * math.cos(angle))
            y = cy - 25 + int(r * math.sin(angle) * 0.75)
            length = 12 + random.randint(0, 8)
            hair_angle = angle + random.uniform(-0.3, 0.3)
            sway = math.sin(t * 2.5 + i * 0.2) * 3
            end_x = x + int(math.cos(hair_angle) * length) + sway
            end_y = y + int(math.sin(hair_angle) * length)
            draw.line([(x, y), (end_x, end_y)], fill=(200 + random.randint(-20, 20), 170 + random.randint(-20, 20), 60 + random.randint(-10, 10)), width=2)
        
        self.draw_eyes(draw, cx, cy, t, frame_num)
        self.draw_nose(draw, cx, cy, t)
        self.draw_mouth(draw, cx, cy, t, frame_num)
        self.draw_ears(draw, cx, cy, t)
    
    def draw_eyes(self, draw, cx, cy, t, frame_num):
        """绘制眼睛（火眼金睛 - 火焰动态）"""
        current_time = frame_num / self.fps
        eye_open = 1.0
        if current_time >= self.next_blink:
            blink_progress = current_time - self.next_blink
            if blink_progress < self.blink_duration:
                eye_open = abs(math.cos(blink_progress / self.blink_duration * math.pi))
            else:
                self.next_blink = current_time + random.uniform(2, 5)
        
        # 眉毛
        for side in [-1, 1]:
            brow_x, brow_y = cx + side * 50, cy - 55
            for i in range(8):
                offset_y = i * 2 - 8
                length = 35 - abs(i - 4) * 3
                draw.line([(brow_x - side * length // 2, brow_y + offset_y), (brow_x + side * length // 2, brow_y + offset_y + int(math.sin(math.radians(15 if side == -1 else -15)) * 10))], fill=(30, 25, 20), width=2)
        
        # 眼睛
        for side in [-1, 1]:
            eye_x, eye_y = cx + side * 42, cy - 22
            draw.ellipse([eye_x - 28, eye_y - 24, eye_x + 28, eye_y + 24], fill=(200, 160, 100))
            
            eye_height = int(22 * eye_open)
            if eye_open > 0.15:
                draw.ellipse([eye_x - 24, eye_y - eye_height, eye_x + 24, eye_y + eye_height], fill=(255, 255, 255))
                
                # 火眼金睛
                draw.ellipse([eye_x - 14, eye_y - 14, eye_x + 14, eye_y + 14], fill=(255, 180, 0))
                draw.ellipse([eye_x - 11, eye_y - 11, eye_x + 11, eye_y + 11], fill=(255, 120, 0))
                draw.ellipse([eye_x - 6, eye_y - 6, eye_x + 6, eye_y + 6], fill=(20, 15, 10))
                
                # 火焰效果
                flame_phase = (frame_num % 30) / 30
                flame_intensity = abs(math.sin(flame_phase * math.pi * 2))
                if flame_intensity > 0.3:
                    flame_color = (255, int(50 + flame_intensity * 100), 0)
                    for i in range(3):
                        flame_size = int(5 + flame_intensity * 3 + i)
                        draw.ellipse([eye_x - 20 - i * 2, eye_y - flame_size, eye_x - 14 - i * 2, eye_y + flame_size], fill=flame_color)
                        draw.ellipse([eye_x + 14 + i * 2, eye_y - flame_size, eye_x + 20 + i * 2, eye_y + flame_size], fill=flame_color)
                
                # 高光
                draw.ellipse([eye_x + 4, eye_y - 9, eye_x + 10, eye_y - 3], fill=(255, 255, 255))
                draw.ellipse([eye_x - 8, eye_y + 3, eye_x - 4, eye_y + 7], fill=(255, 255, 255))
    
    def draw_nose(self, draw, cx, cy, t):
        """绘制鼻子"""
        nose_y = cy + 18
        draw.line([(cx - 2, cy - 12), (cx - 2, nose_y + 12)], fill=(180, 140, 90), width=4)
        draw.line([(cx + 2, cy - 12), (cx + 2, nose_y + 12)], fill=(230, 190, 140), width=3)
        draw.ellipse([cx - 14, nose_y - 2, cx + 14, nose_y + 18], fill=(235, 195, 140))
        draw.ellipse([cx - 8, nose_y + 2, cx + 4, nose_y + 10], fill=(255, 230, 200))
        draw.ellipse([cx - 9, nose_y + 6, cx - 2, nose_y + 12], fill=(140, 110, 80))
        draw.ellipse([cx + 2, nose_y + 6, cx + 9, nose_y + 12], fill=(140, 110, 80))
    
    def draw_mouth(self, draw, cx, cy, t, frame_num):
        """绘制嘴巴"""
        mouth_y = cy + 48
        smile_intensity = 0.5 + 0.3 * math.sin(t * 0.8)
        smile_width = 35 + int(smile_intensity * 10)
        smile_height = 12 + int(smile_intensity * 8)
        
        draw.arc([cx - smile_width - 5, mouth_y - smile_height - 5, cx + smile_width + 5, mouth_y + 5], start=185, end=355, fill=(180, 80, 80), width=4)
        draw.arc([cx - smile_width, mouth_y - 2, cx + smile_width, mouth_y + smile_height + 8], start=5, end=175, fill=(180, 80, 80), width=4)
        
        open_height = int(smile_height * 0.2)
        if open_height > 3:
            draw.chord([cx - smile_width + 8, mouth_y - 2, cx + smile_width - 8, mouth_y + open_height + 8], start=5, end=175, fill=(100, 35, 35))
            draw.ellipse([cx - 12, mouth_y + open_height, cx + 12, mouth_y + open_height + 8], fill=(200, 100, 100))
    
    def draw_ears(self, draw, cx, cy, t):
        """绘制耳朵"""
        for side in [-1, 1]:
            ear_x, ear_y = cx + side * 100, cy - 8
            draw.ellipse([ear_x - 25 + side * 3, ear_y - 35 + 3, ear_x + 25 + side * 3, ear_y + 35 + 3], fill=(200, 165, 60))
            draw.ellipse([ear_x - 24, ear_y - 36, ear_x + 24, ear_y + 36], fill=(235, 200, 85))
            draw.ellipse([ear_x - 18, ear_y - 25, ear_x + 18, ear_y + 25], fill=(255, 200, 170))
    
    def draw_headband(self, draw, t):
        """绘制金箍（金属质感）"""
        cx, cy = self.center_x, self.center_y
        band_y = cy - 95
        
        draw.arc([cx - 105, band_y - 32, cx + 105, band_y + 62], start=195, end=345, fill=(180, 140, 30), width=14)
        draw.arc([cx - 102, band_y - 30, cx + 102, band_y + 60], start=198, end=342, fill=(255, 210, 80), width=12)
        draw.arc([cx - 98, band_y - 25, cx + 98, band_y + 55], start=210, end=330, fill=(255, 240, 150), width=6)
        
        for i in range(-3, 4):
            x, y = cx + i * 25, band_y + 15 + int(abs(i) * 3)
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(200, 160, 40))
        
        # 宝石（发光）
        gem_x, gem_y = cx, band_y + 18
        glow_radius = 20 + int(math.sin(t * 3) * 3)
        for r in range(glow_radius, 12, -2):
            alpha = int(100 * (1 - r / glow_radius))
            draw.ellipse([gem_x - r, gem_y - r, gem_x + r, gem_y + r], fill=(255, 100 + alpha, 100))
        draw.ellipse([gem_x - 16, gem_y - 16, gem_x + 16, gem_y + 16], fill=(255, 50, 50))
        draw.ellipse([gem_x - 10, gem_y - 10, gem_x + 6, gem_y + 6], fill=(255, 150, 150))
        draw.ellipse([gem_x - 6, gem_y - 6, gem_x + 2, gem_y + 2], fill=(255, 200, 200))
    
    def draw_hair(self, draw, t):
        """绘制毛发（自然飘动）"""
        cx, cy = self.center_x, self.center_y
        
        for length_base, color, sway_mult in [(25, (190, 160, 50), 0.8), (22, (210, 180, 70), 1.0), (18, (230, 200, 90), 1.2)]:
            for i in range(35):
                angle = (i / 35) * math.pi - math.pi / 2
                base_x = cx + int(75 * math.cos(angle))
                base_y = cy - 55 + int(45 * math.sin(angle))
                length = length_base + random.randint(0, 10)
                wave1 = math.sin(t * 2.5 + i * 0.25) * 6 * sway_mult
                wave2 = math.sin(t * 1.8 + i * 0.4) * 3 * sway_mult
                end_x = base_x + int(math.cos(angle) * length) + wave1 + wave2
                end_y = base_y + int(math.sin(angle) * length) + wave2 * 0.5
                draw.line([(base_x, base_y), (end_x, end_y)], fill=(color[0] + random.randint(-10, 10), color[1] + random.randint(-10, 10), color[2] + random.randint(-5, 5)), width=3)
        
        # 鬓角
        for side in [-1, 1]:
            base_x, base_y = cx + side * 85, cy - 15
            for i in range(8):
                y_offset = i * 12
                length = 28 - i * 2
                sway = math.sin(t * 2 + i * 0.5) * 4
                draw.line([(base_x, base_y + y_offset - 8), (base_x + side * length + sway, base_y + y_offset)], fill=(200, 170, 60), width=2)
    
    def draw_staff(self, img, t, frame_num):
        """绘制金箍棒（金属光泽 + 旋转动画）"""
        draw = ImageDraw.Draw(img)
        
        self.staff_angle = t * 80
        self.staff_swing = math.sin(t * 1.5) * 20
        staff_cx, staff_cy = self.center_x + 160, self.center_y + 120
        staff_length, staff_width = 320, 14
        
        angle_rad = math.radians(self.staff_angle + self.staff_swing)
        dx = math.cos(angle_rad) * staff_length / 2
        dy = math.sin(angle_rad) * staff_length / 2
        
        # 阴影
        for i in range(staff_width):
            offset = i - staff_width // 2
            x1 = staff_cx + dx + offset * math.sin(angle_rad) + 4
            y1 = staff_cy + dy - offset * math.cos(angle_rad) + 4
            x2 = staff_cx - dx + offset * math.sin(angle_rad) + 4
            y2 = staff_cy - dy - offset * math.cos(angle_rad) + 4
            draw.line([(x1, y1), (x2, y2)], fill=(80, 60, 20), width=1)
        
        # 主体（渐变光泽）
        for i in range(staff_width):
            offset = i - staff_width // 2
            brightness = 1 - abs(offset) / (staff_width // 2) * 0.4
            gloss = math.sin(i * 0.8) * 0.15
            brightness = max(0.5, min(1.0, brightness + gloss))
            color = (int(255 * brightness), int(210 * brightness), int(60 * brightness))
            x1 = staff_cx + dx + offset * math.sin(angle_rad)
            y1 = staff_cy + dy - offset * math.cos(angle_rad)
            x2 = staff_cx - dx + offset * math.sin(angle_rad)
            y2 = staff_cy - dy - offset * math.cos(angle_rad)
            draw.line([(x1, y1), (x2, y2)], fill=color, width=1)
        
        # 纹路
        for i in range(-8, 9):
            pattern_x = staff_cx + i * 18 * math.cos(angle_rad)
            pattern_y = staff_cy + i * 18 * math.sin(angle_rad)
            draw.ellipse([pattern_x - 3, pattern_y - 3, pattern_x + 3, pattern_y + 3], fill=(180, 140, 30))
            draw.ellipse([pattern_x - 2, pattern_y - 2, pattern_x + 2, pattern_y + 2], fill=(220, 180, 50))
        
        # 金箍
        for end in [1, -1]:
            ring_x = staff_cx + end * dx
            ring_y = staff_cy + end * dy
            ring_radius = 18
            draw.ellipse([ring_x - ring_radius + 2, ring_y - ring_radius + 2, ring_x + ring_radius + 2, ring_y + ring_radius + 2], fill=(100, 80, 20))
            draw.ellipse([ring_x - ring_radius, ring_y - ring_radius, ring_x + ring_radius, ring_y + ring_radius], outline=(255, 200, 50), width=6)
            draw.ellipse([ring_x - ring_radius + 4, ring_y - ring_radius + 4, ring_x + ring_radius - 4, ring_y + ring_radius - 4], outline=(255, 230, 100), width=3)
            draw.arc([ring_x - ring_radius + 2, ring_y - ring_radius + 2, ring_x + ring_radius - 2, ring_y + ring_radius - 2], start=30, end=150, fill=(255, 250, 200), width=2)
    
    def draw_arms(self, draw, t):
        """绘制手臂"""
        cx, cy = self.center_x, self.center_y + 180
        
        # 左臂
        for i in range(len([(cx - 65, cy - 25), (cx - 90, cy + 10), (cx - 115, cy + 60), (cx - 130, cy + 110)]) - 1):
            draw.line([(cx - 65 - i * 25, cy - 25 + i * 35), (cx - 90 - i * 25, cy + 10 + i * 35)], fill=(235, 200, 85), width=25)
        draw.ellipse([cx - 168, cy + 110, cx - 132, cy + 140], fill=(235, 200, 85))
        
        # 右臂
        for i in range(len([(cx + 65, cy - 25), (cx + 100, cy + 15), (cx + 130, cy + 60), (cx + 150, cy + 110)]) - 1):
            draw.line([(cx + 65 + i * 25, cy - 25 + i * 35), (cx + 100 + i * 25, cy + 15 + i * 35)], fill=(235, 200, 85), width=25)
        draw.ellipse([cx + 132, cy + 95, cx + 168, cy + 125], fill=(235, 200, 85))
    
    def draw_title(self, draw, t):
        """绘制标题"""
        try:
            font = ImageFont.truetype("msyh.ttc", 42)
            small_font = ImageFont.truetype("msyh.ttc", 20)
        except:
            font = ImageFont.load_default()
            small_font = font
        
        title = "孙悟空 v2"
        bbox = draw.textbbox((0, 0), title, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 130), title, fill=(50, 40, 30), font=font)
        
        subtitle = "动画电影级别 · 火眼金睛 · 金箍棒"
        bbox = draw.textbbox((0, 0), subtitle, font=small_font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 75), subtitle, fill=(100, 90, 80), font=small_font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.fps
        img = Image.new("RGB", (self.width, self.height), (255, 200, 150))
        
        self.draw_background(img, t)
        self.draw_body(ImageDraw.Draw(img), t)
        self.draw_arms(ImageDraw.Draw(img), t)
        self.draw_head(ImageDraw.Draw(img), t, frame_num)
        self.draw_hair(ImageDraw.Draw(img), t)
        self.draw_headband(ImageDraw.Draw(img), t)
        self.draw_staff(img, t, frame_num)
        self.draw_title(ImageDraw.Draw(img), t)
        
        return img
    
    def create_video(self):
        """创建视频"""
        print("=" * 60)
        print("孙悟空 v2 - 动画电影级别")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"\n[1/2] 生成 {self.total_frames} 帧（30fps）...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            if i % 30 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        print("\n[2/2] 合成视频...")
        import subprocess
        output_path = os.path.join(self.output_dir, "sun_wukong_v2.mp4")
        cmd = ["ffmpeg", "-y", "-framerate", str(self.fps), "-i", os.path.join(frames_dir, "frame_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-t", str(self.duration), output_path]
        subprocess.run(cmd, capture_output=True)
        print(f"  视频保存: {output_path}")
        
        import shutil
        shutil.rmtree(frames_dir)
        
        print("\n" + "=" * 60)
        print("创作完成！")
        print("=" * 60)
        
        os.startfile(output_path)

if __name__ == "__main__":
    creator = SunWukongV2()
    creator.create_video()
