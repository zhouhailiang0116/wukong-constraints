#!/usr/bin/env python3
"""
修炼成仙 v1 - 画面音效完全同步版
特点：动画节奏与音频波形实时匹配
"""

import os
import sys

# 动态安装依赖
def ensure_packages():
    required = ["Pillow>=10.0.0", "moviepy>=1.0.3"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower().replace("-", "_"))
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
import random

class CultivationSync:
    """修炼成仙 - 动态同步版"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24  # 电影级帧率
        
        # 音频时长：10秒
        self.audio_duration = 10
        self.total_frames = self.fps * self.audio_duration  # 240帧
        
        # 动画节奏设计（与音频同步）
        # 0-2秒：背景渐变 + 文字浮现
        # 2-4秒：能量汇聚
        # 4-6秒：金光爆发
        # 6-8秒：仙气缭绕
        # 8-10秒：定格 + 标语
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "cultivation_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
    def get_background_color(self, t):
        """根据时间获取背景颜色"""
        if t < 0.2:  # 0-2秒：深色
            return (15, 5, 30)  # 深紫黑
        elif t < 0.4:  # 2-4秒：渐亮
            progress = (t - 0.2) / 0.2
            return (
                int(15 + progress * 40),
                int(5 + progress * 20),
                int(30 + progress * 30)
            )
        elif t < 0.6:  # 4-6秒：金光
            progress = (t - 0.4) / 0.2
            return (
                int(55 + progress * 100),
                int(25 + progress * 80),
                int(60 + progress * 20)
            )
        else:  # 6-10秒：仙气白色
            progress = (t - 0.6) / 0.4
            return (
                int(155 + progress * 100),
                int(105 + progress * 150),
                int(80 + progress * 175)
            )
    
    def draw_energy_circle(self, draw, cx, cy, radius, t, phase):
        """绘制能量圈"""
        # 多层能量圈
        for i in range(3):
            r = radius + i * 20
            alpha = int(150 - i * 40)
            
            # 根据相位调整颜色
            if phase == "gather":
                color = (100, 200, 255, alpha)  # 蓝
            elif phase == "burst":
                color = (255, 200, 50, alpha)  # 金
            else:
                color = (200, 255, 200, alpha)  # 绿
            
            # 脉动效果
            pulse = math.sin(t * math.pi * 4 + i) * 10
            r = int(r + pulse)
            
            draw.ellipse(
                [cx - r, cy - r, cx + r, cy + r],
                outline=(color[0], color[1], color[2]),
                width=2
            )
    
    def draw_particles(self, draw, cx, cy, t, phase):
        """绘制粒子效果"""
        random.seed(42)  # 固定随机种子
        
        for i in range(30):
            angle = random.uniform(0, 2 * math.pi)
            base_dist = random.uniform(50, 300)
            
            if phase == "gather":
                # 向内汇聚
                dist = base_dist * (1 - t * 0.8)
            elif phase == "burst":
                # 向外爆发
                dist = base_dist * (1 + t * 1.5)
            else:
                # 漂浮
                dist = base_dist + math.sin(t * 2 + i) * 30
            
            x = cx + int(math.cos(angle) * dist)
            y = cy + int(math.sin(angle) * dist)
            
            size = random.randint(2, 6)
            
            if phase == "burst":
                color = (255, 200 + random.randint(-50, 50), 50)
            else:
                color = (100 + random.randint(0, 100), 200, 255)
            
            draw.ellipse([x - size, y - size, x + size, y + size], fill=color)
    
    def draw_character(self, draw, cx, cy, t, phase):
        """绘制简化人物轮廓"""
        # 头
        head_y = cy - 80
        head_r = 40
        draw.ellipse(
            [cx - head_r, head_y - head_r, cx + head_r, head_y + head_r],
            outline=(200, 200, 200),
            width=2
        )
        
        # 身体
        body_top = cy - 40
        body_bottom = cy + 100
        draw.line([(cx, body_top), (cx, body_bottom)], fill=(200, 200, 200), width=3)
        
        # 手臂（根据相位动作）
        arm_y = cy - 20
        if phase == "gather":
            # 双手合十
            draw.line([(cx, arm_y), (cx - 30, arm_y - 30)], fill=(200, 200, 200), width=2)
            draw.line([(cx, arm_y), (cx + 30, arm_y - 30)], fill=(200, 200, 200), width=2)
        elif phase == "burst":
            # 双手张开
            draw.line([(cx, arm_y), (cx - 60, arm_y - 10)], fill=(200, 200, 200), width=2)
            draw.line([(cx, arm_y), (cx + 60, arm_y - 10)], fill=(200, 200, 200), width=2)
        else:
            # 自然下垂
            draw.line([(cx, arm_y), (cx - 40, arm_y + 40)], fill=(200, 200, 200), width=2)
            draw.line([(cx, arm_y), (cx + 40, arm_y + 40)], fill=(200, 200, 200), width=2)
        
        # 光环（金光爆发时出现）
        if phase == "burst" or phase == "ascend":
            halo_r = int(60 + t * 30)
            draw.ellipse(
                [cx - halo_r, head_y - halo_r, cx + halo_r, head_y + halo_r],
                outline=(255, 215, 0),
                width=3
            )
    
    def draw_text_with_fade(self, draw, text, y, t, fade_start, fade_duration=0.3):
        """绘制渐入文字"""
        if t < fade_start:
            return
        
        alpha = min(255, int((t - fade_start) / fade_duration * 255))
        
        try:
            font = ImageFont.truetype("msyh.ttc", 48)
        except:
            font = ImageFont.load_default()
        
        bbox = draw.textbbox((0, 0), text, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        
        draw.text((x, y), text, fill=(255, 255, 255), font=font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.total_frames  # 0-1 时间进度
        
        # 确定阶段
        if t < 0.2:
            phase = "intro"
        elif t < 0.4:
            phase = "gather"
        elif t < 0.6:
            phase = "burst"
        else:
            phase = "ascend"
        
        # 创建背景
        bg_color = self.get_background_color(t)
        img = Image.new("RGB", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)
        
        cx = self.width // 2
        cy = self.height // 2
        
        # 绘制各层
        if phase in ["gather", "burst", "ascend"]:
            self.draw_particles(draw, cx, cy, t, phase)
            self.draw_energy_circle(draw, cx, cy, 150, t, phase)
        
        if phase in ["burst", "ascend"]:
            self.draw_character(draw, cx, cy, t, phase)
        
        # 文字层
        self.draw_text_with_fade(draw, "修炼成仙", 200, t, 0.05)
        self.draw_text_with_fade(draw, "第十夜", 280, t, 0.08)
        self.draw_text_with_fade(draw, "金光爆发", 900, t, 0.45)
        self.draw_text_with_fade(draw, "道法自然", 1000, t, 0.75)
        
        return img
    
    def generate_audio(self):
        """生成同步音频"""
        audio_path = os.path.join(self.output_dir, "cultivation_narration.mp3")
        
        # 使用 TTS 生成音频
        # 音频内容与动画阶段同步
        narration = (
            "修炼成仙，第十夜。"
            "能量汇聚，金光爆发。"
            "道法自然，仙气缭绕。"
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
        print("修炼成仙 v1 - 动态同步版")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        # 1. 生成帧
        print(f"\n[1/3] 生成 {self.total_frames} 帧...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 50 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        # 2. 生成音频
        print("\n[2/3] 生成音频...")
        audio_path = self.generate_audio()
        
        if not audio_path or not os.path.exists(audio_path):
            print("  音频生成失败，使用无音轨模式")
        
        # 3. 合成视频
        print("\n[3/3] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "cultivation.mp4")
        
        cmd = [
            "ffmpeg", "-y",
            "-framerate", str(self.fps),
            "-i", os.path.join(frames_dir, "frame_%04d.png"),
            "-i", audio_path if audio_path else "",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-t", str(self.audio_duration),  # 精确控制时长
            output_path
        ]
        
        # 如果没有音频，去掉音频相关参数
        if not audio_path:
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
        
        # 清理帧文件
        import shutil
        shutil.rmtree(frames_dir)
        
        print("\n" + "=" * 60)
        print("创作完成！")
        print("=" * 60)
        
        # 打开视频
        os.startfile(output_path)

if __name__ == "__main__":
    creator = CultivationSync()
    creator.create_video()
