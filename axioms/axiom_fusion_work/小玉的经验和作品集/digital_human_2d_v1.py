#!/usr/bin/env python3
"""
数字人 v1 - 2D 卡通头像动画
特点：无需 GPU，用 2D 动画模拟数字人效果
适合：低配置机器，快速体验数字人概念
"""

import os
import sys
import math
import random

def ensure_packages():
    required = ["Pillow>=10.0.0", "edge-tts>=6.1.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower().replace("-", "_"))
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont, ImageFilter

class DigitalHuman2D:
    """2D 数字人 - 卡通头像动画"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.audio_duration = 12
        self.total_frames = self.fps * self.audio_duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "digital_human_2d_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 头像参数
        self.avatar_x = self.width // 2
        self.avatar_y = self.height // 2 - 100
        self.avatar_radius = 150
        
        # 眼睛参数
        self.eye_offset_x = 50
        self.eye_offset_y = -30
        self.eye_radius = 25
        self.pupil_radius = 10
        
        # 嘴巴参数
        self.mouth_y = 60
        
        # 动画状态
        self.blink_timer = 0
        self.blink_duration = 0.1  # 眨眼持续 0.1 秒
        self.next_blink = random.uniform(2, 5)  # 下次眨眼时间
        
        # 说话状态
        self.is_speaking = False
        self.speak_start_frame = 48  # 第 2 秒开始说话
        self.mouth_open_amount = 0
    
    def draw_avatar_base(self, draw, t):
        """绘制头像基础（脸型、头发、衣服）"""
        # 脸型（椭圆）
        face_color = (255, 220, 185)  # 肤色
        draw.ellipse([
            self.avatar_x - self.avatar_radius,
            self.avatar_y - self.avatar_radius * 1.2,
            self.avatar_x + self.avatar_radius,
            self.avatar_y + self.avatar_radius * 0.8
        ], fill=face_color)
        
        # 头发（黑色弧形）
        hair_color = (40, 30, 25)
        draw.pieslice([
            self.avatar_x - self.avatar_radius - 20,
            self.avatar_y - self.avatar_radius * 1.5,
            self.avatar_x + self.avatar_radius + 20,
            self.avatar_y + self.avatar_radius * 0.3
        ], start=0, end=180, fill=hair_color)
        
        # 衣服（简单 V 领）
        clothes_color = (70, 130, 180)  # 钢蓝色
        clothes_points = [
            (self.avatar_x - 80, self.avatar_y + 120),
            (self.avatar_x - 150, self.height),
            (self.avatar_x + 150, self.height),
            (self.avatar_x + 80, self.avatar_y + 120),
        ]
        draw.polygon(clothes_points, fill=clothes_color)
        
        # V 领
        v_points = [
            (self.avatar_x - 30, self.avatar_y + 120),
            (self.avatar_x, self.avatar_y + 160),
            (self.avatar_x + 30, self.avatar_y + 120),
        ]
        draw.polygon(v_points, fill=face_color)
    
    def draw_eyes(self, draw, t, frame_num):
        """绘制眼睛（含眨眼动画）"""
        # 计算眨眼
        current_time = frame_num / self.fps
        eye_open = 1.0
        
        if current_time >= self.next_blink:
            blink_progress = current_time - self.next_blink
            if blink_progress < self.blink_duration:
                eye_open = 1.0 - math.sin(blink_progress / self.blink_duration * math.pi)
            else:
                self.next_blink = current_time + random.uniform(2, 5)
        
        for side in [-1, 1]:
            eye_x = self.avatar_x + side * self.eye_offset_x
            eye_y = self.avatar_y + self.eye_offset_y
            
            # 眼白
            if eye_open > 0.1:
                eye_height = int(self.eye_radius * eye_open)
                draw.ellipse([
                    eye_x - self.eye_radius,
                    eye_y - eye_height,
                    eye_x + self.eye_radius,
                    eye_y + eye_height
                ], fill=(255, 255, 255))
                
                # 瞳孔
                pupil_y = eye_y + math.sin(t * 2) * 3  # 轻微上下移动
                draw.ellipse([
                    eye_x - self.pupil_radius,
                    pupil_y - self.pupil_radius,
                    eye_x + self.pupil_radius,
                    pupil_y + self.pupil_radius
                ], fill=(40, 30, 25))
                
                # 眼睛高光
                highlight_x = eye_x + 5
                highlight_y = pupil_y - 5
                draw.ellipse([
                    highlight_x - 3, highlight_y - 3,
                    highlight_x + 3, highlight_y + 3
                ], fill=(255, 255, 255))
    
    def draw_mouth(self, draw, t, frame_num):
        """绘制嘴巴（含说话动画）"""
        mouth_x = self.avatar_x
        mouth_y = self.avatar_y + self.mouth_y
        
        # 计算说话时的嘴巴开合
        if frame_num >= self.speak_start_frame:
            speak_t = (frame_num - self.speak_start_frame) / self.fps
            if speak_t < 8:  # 说话持续 8 秒
                # 嘴巴开合动画（模拟说话）
                self.mouth_open_amount = abs(math.sin(speak_t * 8)) * 0.7 + 0.1
            else:
                self.mouth_open_amount = 0.1
        else:
            self.mouth_open_amount = 0.1  # 闭合状态
        
        mouth_height = int(15 * self.mouth_open_amount)
        mouth_width = 40
        
        # 嘴唇
        lip_color = (200, 120, 120)
        
        if mouth_height > 5:
            # 张嘴状态
            draw.ellipse([
                mouth_x - mouth_width,
                mouth_y - mouth_height,
                mouth_x + mouth_width,
                mouth_y + mouth_height
            ], fill=(180, 80, 80))  # 口腔颜色
            
            # 上唇
            draw.arc([
                mouth_x - mouth_width - 5,
                mouth_y - mouth_height - 10,
                mouth_x + mouth_width + 5,
                mouth_y + mouth_height
            ], start=200, end=340, fill=lip_color, width=4)
            
            # 下唇
            draw.arc([
                mouth_x - mouth_width - 5,
                mouth_y - mouth_height,
                mouth_x + mouth_width + 5,
                mouth_y + mouth_height + 10
            ], start=20, end=160, fill=lip_color, width=4)
        else:
            # 闭嘴状态
            draw.arc([
                mouth_x - mouth_width,
                mouth_y - 10,
                mouth_x + mouth_width,
                mouth_y + 10
            ], start=0, end=180, fill=lip_color, width=3)
    
    def draw_nose(self, draw, t):
        """绘制鼻子"""
        nose_x = self.avatar_x
        nose_y = self.avatar_y + 15
        
        # 简单的鼻子线条
        draw.arc([
            nose_x - 15, nose_y - 10,
            nose_x + 15, nose_y + 20
        ], start=270, end=450, fill=(220, 180, 150), width=2)
    
    def draw_eyebrows(self, draw, t):
        """绘制眉毛"""
        brow_color = (60, 40, 30)
        
        for side in [-1, 1]:
            brow_x = self.avatar_x + side * self.eye_offset_x
            brow_y = self.avatar_y + self.eye_offset_y - 40
            
            # 眉毛弧度
            draw.arc([
                brow_x - 30, brow_y - 10,
                brow_x + 30, brow_y + 10
            ], start=180 if side == -1 else 0, 
               end=360 if side == -1 else 180, 
               fill=brow_color, width=4)
    
    def draw_background(self, draw, t):
        """绘制背景"""
        # 渐变背景
        for y in range(self.height):
            progress = y / self.height
            r = int(240 - progress * 30)
            g = int(245 - progress * 40)
            b = int(250 - progress * 20)
            draw.line([(0, y), (self.width, y)], fill=(r, g, b))
        
        # 装饰圆圈
        for i in range(5):
            cx = 100 + i * 150
            cy = 100 + int(math.sin(t * 0.5 + i) * 30)
            radius = 30 + i * 5
            alpha = 50 + i * 10
            draw.ellipse([
                cx - radius, cy - radius,
                cx + radius, cy + radius
            ], outline=(200, 200, 220), width=2)
    
    def draw_speech_bubble(self, draw, t, frame_num):
        """绘制对话气泡"""
        if frame_num >= self.speak_start_frame:
            speak_t = (frame_num - self.speak_start_frame) / self.fps
            
            if speak_t < 8:
                # 气泡出现动画
                bubble_alpha = min(1.0, speak_t * 2)
                
                # 气泡位置
                bubble_x = self.width - 200
                bubble_y = 150
                
                # 气泡背景
                bubble_width = 160
                bubble_height = 80
                
                # 绘制气泡
                draw.rounded_rectangle([
                    bubble_x - bubble_width,
                    bubble_y - bubble_height // 2,
                    bubble_x + bubble_width,
                    bubble_y + bubble_height // 2
                ], radius=20, fill=(255, 255, 255))
                
                # 气泡尾巴
                tail_points = [
                    (bubble_x - 80, bubble_y + 30),
                    (bubble_x - 120, bubble_y + 60),
                    (bubble_x - 60, bubble_y + 30)
                ]
                draw.polygon(tail_points, fill=(255, 255, 255))
                
                # 对话文字（分段显示）
                texts = [
                    "你好，我是数字人",
                    "我可以说话了",
                    "这是我的声音"
                ]
                text_index = int(speak_t // 2.5) % len(texts)
                
                try:
                    font = ImageFont.truetype("msyh.ttc", 20)
                except:
                    font = ImageFont.load_default()
                
                text = texts[text_index]
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                draw.text((bubble_x - text_width // 2, bubble_y - 10), 
                         text, fill=(50, 50, 50), font=font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.fps
        
        # 背景
        img = Image.new("RGB", (self.width, self.height), (245, 248, 250))
        draw = ImageDraw.Draw(img)
        
        # 绘制背景
        self.draw_background(draw, t)
        
        # 绘制头像
        self.draw_avatar_base(draw, t)
        self.draw_eyebrows(draw, t)
        self.draw_eyes(draw, t, frame_num)
        self.draw_nose(draw, t)
        self.draw_mouth(draw, t, frame_num)
        
        # 绘制对话气泡
        self.draw_speech_bubble(draw, t, frame_num)
        
        # 底部标题
        try:
            font = ImageFont.truetype("msyh.ttc", 24)
        except:
            font = ImageFont.load_default()
        
        title = "数字人 v1 - 2D 卡通版"
        bbox = draw.textbbox((0, 0), title, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 100), title, fill=(100, 100, 100), font=font)
        
        subtitle = "无需 GPU，快速体验数字人概念"
        bbox = draw.textbbox((0, 0), subtitle, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 60), subtitle, fill=(150, 150, 150), font=font)
        
        return img
    
    def generate_audio(self):
        """生成音频"""
        audio_path = os.path.join(self.output_dir, "digital_human_narration.mp3")
        
        narration = (
            "你好，我是数字人小玉。"
            "这是一个2D卡通版本的数字人演示。"
            "虽然我没有真正的3D面孔，但我依然可以说话。"
            "眨眼、张嘴、表情，都是用代码实现的。"
            "这展示了数字人的基本概念。"
            "感谢观看！"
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
        print("数字人 v1 - 2D 卡通版")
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
        
        output_path = os.path.join(self.output_dir, "digital_human_2d.mp4")
        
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
    creator = DigitalHuman2D()
    creator.create_video()
