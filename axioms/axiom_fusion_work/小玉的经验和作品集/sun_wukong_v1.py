#!/usr/bin/env python3
"""
孙悟空 v1 - 人物形象创作
特点：精细人物设计，多层绘制，动态表情
适合：IP形象、动画角色、漫画创作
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

class SunWukong:
    """孙悟空人物形象创作"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.duration = 10
        self.total_frames = self.fps * self.duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "sun_wukong_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 人物参数
        self.center_x = self.width // 2
        self.center_y = self.height // 2 - 50
        
        # 动画参数
        self.blink_timer = 0
        self.next_blink = random.uniform(2, 4)
        self.is_blinking = False
        self.blink_progress = 0
        
        # 金箍棒旋转
        self.staff_angle = 0
        
    def draw_background(self, img, t):
        """绘制背景 - 天宫云海"""
        draw = ImageDraw.Draw(img)
        
        # 渐变天空
        for y in range(self.height):
            progress = y / self.height
            r = int(255 - progress * 50)
            g = int(200 - progress * 100)
            b = int(150 - progress * 50)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # 云海（多层）
        cloud_colors = [(255, 255, 255, 80), (240, 245, 255, 60), (230, 240, 255, 40)]
        
        for layer, (r, g, b, alpha) in enumerate(cloud_colors):
            offset_y = layer * 30 + int(math.sin(t + layer) * 20)
            for i in range(8):
                cx = 50 + i * 100 + int(math.sin(t * 0.5 + i) * 30)
                cy = 900 + offset_y + int(math.cos(t * 0.3 + i * 0.5) * 40)
                rx = 80 + layer * 10
                ry = 30 + layer * 5
                
                # 绘制云朵
                for j in range(5):
                    ox = cx + j * 20 - 40
                    oy = cy + int(math.sin(j) * 10)
                    draw.ellipse([ox - rx, oy - ry, ox + rx, oy + ry], 
                                fill=(r, g, b))
        
        # 远山
        for i in range(3):
            mountain_y = 600 + i * 150
            points = [
                (0, self.height),
                (100 + i * 80, mountain_y),
                (250 + i * 50, mountain_y - 100),
                (400 - i * 30, mountain_y),
                (self.width, self.height)
            ]
            gray = 150 + i * 30
            draw.polygon(points, fill=(gray, gray + 20, gray + 40))
    
    def draw_body(self, draw, t):
        """绘制身体"""
        cx, cy = self.center_x, self.center_y + 180
        
        # 披风（红色）
        cape_points = [
            (cx - 120, cy - 80),
            (cx - 180, cy + 200),
            (cx - 100, cy + 250),
            (cx, cy + 180),
            (cx + 100, cy + 250),
            (cx + 180, cy + 200),
            (cx + 120, cy - 80),
        ]
        draw.polygon(cape_points, fill=(200, 50, 50))
        
        # 披风内衬（金色）
        inner_cape = [
            (cx - 100, cy - 60),
            (cx - 140, cy + 150),
            (cx, cy + 140),
            (cx + 140, cy + 150),
            (cx + 100, cy - 60),
        ]
        draw.polygon(inner_cape, fill=(255, 200, 50))
        
        # 身体（黄色毛发）
        body_points = [
            (cx - 60, cy - 40),
            (cx - 80, cy + 100),
            (cx - 60, cy + 180),
            (cx + 60, cy + 180),
            (cx + 80, cy + 100),
            (cx + 60, cy - 40),
        ]
        draw.polygon(body_points, fill=(230, 200, 80))
        
        # 虎皮裙
        skirt_top = cy + 80
        skirt_points = [
            (cx - 70, skirt_top),
            (cx - 90, cy + 180),
            (cx + 90, cy + 180),
            (cx + 70, skirt_top),
        ]
        draw.polygon(skirt_points, fill=(255, 180, 50))
        
        # 虎皮条纹
        for i in range(4):
            y = skirt_top + 30 + i * 25
            draw.line([(cx - 60 + i * 5, y), (cx + 60 - i * 5, y)], 
                     fill=(50, 50, 50), width=3)
    
    def draw_head(self, draw, t, frame_num):
        """绘制头部"""
        cx, cy = self.center_x, self.center_y
        
        # 脸型（黄色毛发底色）
        face_color = (235, 205, 85)
        draw.ellipse([cx - 90, cy - 100, cx + 90, cy + 80], fill=face_color)
        
        # 脸部中心（浅色）
        face_inner = (255, 230, 180)
        draw.ellipse([cx - 70, cy - 70, cx + 70, cy + 60], fill=face_inner)
        
        # 毛发纹理
        for i in range(20):
            angle = (i / 20) * math.pi * 2
            r = 85 + random.randint(-5, 5)
            x = cx + int(r * math.cos(angle))
            y = cy - 20 + int(r * math.sin(angle) * 0.8)
            draw.line([(x, y), (x + int(math.cos(angle) * 8), y + int(math.sin(angle) * 8))],
                     fill=(200, 170, 60), width=2)
        
        # 绘制五官
        self.draw_eyes(draw, cx, cy, t, frame_num)
        self.draw_nose(draw, cx, cy, t)
        self.draw_mouth(draw, cx, cy, t, frame_num)
        self.draw_ears(draw, cx, cy, t)
    
    def draw_eyes(self, draw, cx, cy, t, frame_num):
        """绘制眼睛（火眼金睛）"""
        current_time = frame_num / self.fps
        
        # 眨眼逻辑
        eye_open = 1.0
        if current_time >= self.next_blink:
            blink_duration = 0.15
            blink_progress = current_time - self.next_blink
            if blink_progress < blink_duration:
                eye_open = abs(math.cos(blink_progress / blink_duration * math.pi))
            else:
                self.next_blink = current_time + random.uniform(2, 5)
        
        # 眉毛（黑色，上扬）
        brow_color = (30, 30, 30)
        # 左眉
        draw.arc([cx - 70, cy - 60, cx - 20, cy - 30], 
                start=160, end=280, fill=brow_color, width=5)
        # 右眉
        draw.arc([cx + 20, cy - 60, cx + 70, cy - 30], 
                start=260, end=380, fill=brow_color, width=5)
        
        # 眼睛
        for side in [-1, 1]:
            eye_x = cx + side * 40
            eye_y = cy - 20
            
            # 眼白
            eye_height = int(20 * eye_open)
            if eye_open > 0.1:
                draw.ellipse([eye_x - 22, eye_y - eye_height, 
                             eye_x + 22, eye_y + eye_height], 
                            fill=(255, 255, 255))
                
                # 瞳孔（火眼金睛 - 金色）
                pupil_size = 12
                # 金色瞳孔
                draw.ellipse([eye_x - pupil_size, eye_y - pupil_size,
                             eye_x + pupil_size, eye_y + pupil_size],
                            fill=(255, 180, 0))
                
                # 黑色瞳仁
                draw.ellipse([eye_x - 6, eye_y - 6, eye_x + 6, eye_y + 6],
                            fill=(20, 20, 20))
                
                # 火焰光效（闪烁）
                if frame_num % 12 < 6:
                    flame_color = (255, 100, 0)
                    draw.ellipse([eye_x - 18, eye_y - 8, eye_x - 12, eye_y + 8],
                                fill=flame_color)
                    draw.ellipse([eye_x + 12, eye_y - 8, eye_x + 18, eye_y + 8],
                                fill=flame_color)
                
                # 高光
                draw.ellipse([eye_x + 3, eye_y - 8, eye_x + 8, eye_y - 3],
                            fill=(255, 255, 255))
    
    def draw_nose(self, draw, cx, cy, t):
        """绘制鼻子"""
        nose_y = cy + 15
        
        # 鼻梁
        draw.line([(cx, cy - 10), (cx, nose_y + 10)], fill=(200, 160, 100), width=3)
        
        # 鼻头
        draw.ellipse([cx - 12, nose_y, cx + 12, nose_y + 15], fill=(220, 180, 120))
        
        # 鼻孔
        draw.ellipse([cx - 8, nose_y + 5, cx - 3, nose_y + 10], fill=(150, 120, 80))
        draw.ellipse([cx + 3, nose_y + 5, cx + 8, nose_y + 10], fill=(150, 120, 80))
    
    def draw_mouth(self, draw, cx, cy, t, frame_num):
        """绘制嘴巴"""
        mouth_y = cy + 45
        
        # 微笑
        smile_width = 30 + int(math.sin(t * 2) * 3)
        smile_height = 15 + int(math.sin(t * 3) * 2)
        
        # 嘴唇
        draw.arc([cx - smile_width, mouth_y - smile_height,
                  cx + smile_width, mouth_y + smile_height],
                start=10, end=170, fill=(180, 80, 80), width=4)
        
        # 嘴巴内部（张嘴时）
        if frame_num % 48 < 24:
            draw.chord([cx - smile_width + 5, mouth_y - smile_height + 2,
                        cx + smile_width - 5, mouth_y + smile_height - 2],
                      start=10, end=170, fill=(100, 40, 40))
    
    def draw_ears(self, draw, cx, cy, t):
        """绘制耳朵"""
        ear_color = (235, 205, 85)
        inner_color = (255, 180, 150)
        
        for side in [-1, 1]:
            ear_x = cx + side * 95
            ear_y = cy - 10
            
            # 耳廓
            draw.ellipse([ear_x - 20, ear_y - 30, ear_x + 20, ear_y + 30], 
                        fill=ear_color)
            # 耳洞
            draw.ellipse([ear_x - 10, ear_y - 15, ear_x + 10, ear_y + 15],
                        fill=inner_color)
    
    def draw_headband(self, draw, t):
        """绘制金箍"""
        cx, cy = self.center_x, self.center_y
        
        # 金箍主体
        band_color = (255, 200, 50)
        band_y = cy - 90
        
        # 金箍弧线
        draw.arc([cx - 100, band_y - 30, cx + 100, band_y + 60],
                start=200, end=340, fill=band_color, width=12)
        
        # 金箍装饰（宝石）
        gem_x = cx
        gem_y = band_y + 15
        draw.ellipse([gem_x - 15, gem_y - 15, gem_x + 15, gem_y + 15],
                    fill=(255, 50, 50))
        draw.ellipse([gem_x - 10, gem_y - 10, gem_x + 10, gem_y + 10],
                    fill=(255, 100, 100))
        
        # 两侧装饰
        for side in [-1, 1]:
            x = cx + side * 50
            y = band_y + 10 + int(abs(side) * 5)
            draw.ellipse([x - 8, y - 8, x + 8, y + 8], fill=band_color)
    
    def draw_hair(self, draw, t):
        """绘制毛发"""
        cx, cy = self.center_x, self.center_y
        
        hair_color = (200, 170, 60)
        
        # 头顶毛发
        for i in range(30):
            angle = (i / 30) * math.pi - math.pi / 2
            base_x = cx + int(70 * math.cos(angle))
            base_y = cy - 50 + int(40 * math.sin(angle))
            
            # 毛发长度
            length = 20 + random.randint(0, 15)
            # 飘动动画
            sway = math.sin(t * 3 + i * 0.3) * 5
            
            end_x = base_x + int(math.cos(angle) * length) + sway
            end_y = base_y + int(math.sin(angle) * length)
            
            draw.line([(base_x, base_y), (end_x, end_y)], fill=hair_color, width=3)
        
        # 鬓角毛发
        for side in [-1, 1]:
            base_x = cx + side * 80
            base_y = cy - 20
            for i in range(5):
                y_offset = i * 15
                length = 25 - i * 3
                sway = math.sin(t * 2 + i) * 3
                end_x = base_x + side * length + sway
                end_y = base_y + y_offset
                draw.line([(base_x, base_y + y_offset - 10), (end_x, end_y)],
                         fill=hair_color, width=2)
    
    def draw_staff(self, img, t, frame_num):
        """绘制金箍棒"""
        draw = ImageDraw.Draw(img)
        
        # 金箍棒旋转动画
        self.staff_angle = t * 100  # 度/秒
        
        # 金箍棒位置
        staff_cx = self.center_x + 150
        staff_cy = self.center_y + 100
        
        # 金箍棒参数
        staff_length = 300
        staff_width = 12
        
        # 计算端点
        angle_rad = math.radians(self.staff_angle)
        dx = math.cos(angle_rad) * staff_length / 2
        dy = math.sin(angle_rad) * staff_length / 2
        
        # 金箍棒主体（渐变效果）
        for i in range(staff_width):
            offset = i - staff_width // 2
            brightness = 1 - abs(offset) / (staff_width // 2) * 0.5
            color = (int(255 * brightness), int(200 * brightness), int(50 * brightness))
            
            x1 = staff_cx + dx + offset * math.sin(angle_rad)
            y1 = staff_cy + dy - offset * math.cos(angle_rad)
            x2 = staff_cx - dx + offset * math.sin(angle_rad)
            y2 = staff_cy - dy - offset * math.cos(angle_rad)
            
            draw.line([(x1, y1), (x2, y2)], fill=color, width=1)
        
        # 金箍（两端的金环）
        for end in [1, -1]:
            ring_x = staff_cx + end * dx
            ring_y = staff_cy + end * dy
            
            # 金环
            ring_radius = 15
            draw.ellipse([ring_x - ring_radius, ring_y - ring_radius,
                         ring_x + ring_radius, ring_y + ring_radius],
                        outline=(255, 200, 50), width=4)
            
            # 内环装饰
            draw.ellipse([ring_x - ring_radius + 5, ring_y - ring_radius + 5,
                         ring_x + ring_radius - 5, ring_y + ring_radius - 5],
                        outline=(255, 220, 100), width=2)
        
        # 金箍棒上的纹路
        for i in range(-5, 6):
            pattern_x = staff_cx + i * 20 * math.cos(angle_rad)
            pattern_y = staff_cy + i * 20 * math.sin(angle_rad)
            draw.ellipse([pattern_x - 3, pattern_y - 3, pattern_x + 3, pattern_y + 3],
                        fill=(200, 150, 30))
    
    def draw_arms(self, draw, t):
        """绘制手臂"""
        cx, cy = self.center_x, self.center_y + 180
        
        arm_color = (230, 200, 80)
        
        # 左臂（弯曲）
        left_arm = [
            (cx - 60, cy - 20),
            (cx - 120, cy + 20),
            (cx - 150, cy + 80),
            (cx - 130, cy + 100),
        ]
        # 手掌
        draw.polygon(left_arm, fill=arm_color)
        draw.ellipse([cx - 150, cy + 70, cx - 110, cy + 110], fill=arm_color)
        
        # 右臂（握金箍棒）
        right_arm = [
            (cx + 60, cy - 20),
            (cx + 130, cy + 30),
            (cx + 160, cy + 90),
            (cx + 140, cy + 110),
        ]
        draw.polygon(right_arm, fill=arm_color)
        draw.ellipse([cx + 130, cy + 80, cx + 170, cy + 120], fill=arm_color)
    
    def draw_title(self, draw, t):
        """绘制标题"""
        try:
            font = ImageFont.truetype("msyh.ttc", 36)
            small_font = ImageFont.truetype("msyh.ttc", 18)
        except:
            font = ImageFont.load_default()
            small_font = font
        
        # 标题
        title = "孙悟空"
        bbox = draw.textbbox((0, 0), title, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 120), title, fill=(50, 50, 50), font=font)
        
        # 副标题
        subtitle = "齐天大圣 · 火眼金睛"
        bbox = draw.textbbox((0, 0), subtitle, font=small_font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 70), subtitle, fill=(100, 100, 100), font=small_font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.fps
        
        # 创建图像
        img = Image.new("RGB", (self.width, self.height), (255, 200, 150))
        
        # 绘制各层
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
        print("孙悟空 v1 - 人物形象创作")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"\n[1/2] 生成 {self.total_frames} 帧...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 24 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        print("\n[2/2] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "sun_wukong.mp4")
        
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
    creator = SunWukong()
    creator.create_video()
