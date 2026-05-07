#!/usr/bin/env python3
"""
音乐可视化 v1 - 音频波形艺术
特点：将音乐转化为动态视觉，波形随节拍跳动
适合：音乐视频、艺术装置、舞台背景
"""

import os
import sys
import math
import random
import struct
import wave

def ensure_packages():
    required = ["Pillow>=10.0.0", "numpy>=1.24.0"]
    import subprocess
    for pkg in required:
        try:
            __import__(pkg.split(">=")[0].lower())
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", pkg])

ensure_packages()

from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

class MusicVisualizer:
    """音乐可视化 - 波形艺术"""
    
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.duration = 15
        self.total_frames = self.fps * self.duration
        
        self.output_dir = os.path.join(os.path.dirname(__file__), "..", "output", "music_visualizer_v1")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 可视化参数
        self.num_bars = 64  # 频谱条数
        self.bar_width = 8
        self.bar_gap = 2
        self.max_bar_height = 400
        
        # 颜色主题
        self.themes = {
            "cyber": [(0, 255, 255), (255, 0, 255), (0, 128, 255)],
            "fire": [(255, 100, 0), (255, 200, 0), (255, 50, 50)],
            "ocean": [(0, 100, 255), (0, 200, 255), (100, 255, 200)],
            "aurora": [(0, 255, 128), (128, 0, 255), (255, 128, 0)],
        }
        self.current_theme = "cyber"
        
        # 粒子系统
        self.particles = []
        self.max_particles = 100
        
        # 波形数据（模拟）
        self.waveform_data = self.generate_music_waveform()
    
    def generate_music_waveform(self):
        """生成模拟音乐波形数据"""
        # 创建一个模拟的音乐波形
        # 包含低频节拍、中频旋律、高频装饰
        
        samples_per_frame = 100
        total_samples = self.total_frames * samples_per_frame
        
        waveform = np.zeros(total_samples)
        
        # 低频节拍（模拟鼓点）
        beat_freq = 2.0  # 每 2 秒一个强拍
        for i in range(int(self.duration / beat_freq)):
            beat_start = int(i * beat_freq * self.fps * samples_per_frame)
            beat_duration = int(0.3 * self.fps * samples_per_frame)
            if beat_start + beat_duration < total_samples:
                beat_envelope = np.exp(-np.linspace(0, 5, beat_duration))
                waveform[beat_start:beat_start + beat_duration] += 0.8 * beat_envelope
        
        # 中频旋律（模拟和弦）
        melody_base = 440  # A4
        for i in range(8):
            note_start = int(i * 1.8 * self.fps * samples_per_frame)
            note_duration = int(1.5 * self.fps * samples_per_frame)
            if note_start + note_duration < total_samples:
                # 模拟和弦（多个频率叠加）
                t = np.linspace(0, note_duration / 44100, note_duration)
                freq = melody_base * (2 ** (random.randint(-5, 5) / 12))  # 随机音高
                note = np.sin(2 * np.pi * freq * t) * 0.5
                note += np.sin(2 * np.pi * freq * 1.5 * t) * 0.3  # 泛音
                waveform[note_start:note_start + note_duration] += note * np.exp(-np.linspace(0, 3, note_duration))
        
        # 添加随机高频装饰
        noise = np.random.randn(total_samples) * 0.1
        # 低通滤波模拟
        for i in range(1, total_samples):
            noise[i] = 0.95 * noise[i-1] + 0.05 * noise[i]
        waveform += noise
        
        # 归一化
        waveform = waveform / np.max(np.abs(waveform)) * 0.9
        
        return waveform
    
    def get_frequency_spectrum(self, frame_num):
        """获取当前帧的频谱数据"""
        samples_per_frame = 100
        start = frame_num * samples_per_frame
        end = start + samples_per_frame * 4  # 取 4 帧的数据做 FFT
        
        if end > len(self.waveform_data):
            end = len(self.waveform_data)
        
        segment = self.waveform_data[start:end]
        
        # 简单的频谱模拟（不用 FFT，直接用不同频率的能量）
        spectrum = np.zeros(self.num_bars)
        
        # 低频（左边）
        low_energy = np.mean(np.abs(segment[:len(segment)//4])) if len(segment) > 0 else 0
        spectrum[:16] = low_energy * (1 + 0.3 * np.sin(frame_num * 0.5))
        
        # 中频（中间）
        mid_energy = np.mean(np.abs(segment[len(segment)//4:len(segment)//2])) if len(segment) > 0 else 0
        spectrum[16:48] = mid_energy * (1 + 0.5 * np.sin(frame_num * 0.8))
        
        # 高频（右边）
        high_energy = np.mean(np.abs(segment[len(segment)//2:])) if len(segment) > 0 else 0
        spectrum[48:] = high_energy * (1 + 0.4 * np.sin(frame_num * 1.2))
        
        # 添加随机抖动
        spectrum += np.random.rand(self.num_bars) * 0.1
        
        # 平滑
        for i in range(1, self.num_bars):
            spectrum[i] = 0.7 * spectrum[i] + 0.3 * spectrum[i-1]
        
        return spectrum
    
    def draw_background(self, draw, t, spectrum):
        """绘制背景"""
        # 深色背景
        avg_energy = np.mean(spectrum)
        bg_intensity = int(20 + avg_energy * 40)
        draw.rectangle([0, 0, self.width, self.height], fill=(bg_intensity // 3, bg_intensity // 3, bg_intensity // 2))
        
        # 网格线
        grid_color = (40, 40, 60)
        for i in range(0, self.width, 40):
            draw.line([(i, 0), (i, self.height)], fill=grid_color, width=1)
        for i in range(0, self.height, 40):
            draw.line([(0, i), (self.width, i)], fill=grid_color, width=1)
        
        # 中心光晕（随音乐脉动）
        center_x = self.width // 2
        center_y = self.height // 2
        glow_radius = int(200 + avg_energy * 150)
        
        for r in range(glow_radius, 0, -10):
            alpha = int(30 * (r / glow_radius) * avg_energy)
            colors = self.themes[self.current_theme]
            color = colors[int(t) % len(colors)]
            glow_color = (color[0] // 4, color[1] // 4, color[2] // 4)
            draw.ellipse([center_x - r, center_y - r, center_x + r, center_y + r], 
                        fill=glow_color)
    
    def draw_spectrum_bars(self, draw, t, spectrum):
        """绘制频谱条"""
        colors = self.themes[self.current_theme]
        
        total_width = self.num_bars * (self.bar_width + self.bar_gap)
        start_x = (self.width - total_width) // 2
        base_y = self.height - 200
        
        for i, energy in enumerate(spectrum):
            bar_height = int(energy * self.max_bar_height)
            x = start_x + i * (self.bar_width + self.bar_gap)
            
            # 颜色渐变
            progress = i / self.num_bars
            color_idx = int(progress * len(colors))
            if color_idx >= len(colors):
                color_idx = len(colors) - 1
            color = colors[color_idx]
            
            # 发光效果
            glow_intensity = int(50 + energy * 100)
            glow_color = (min(255, color[0] + glow_intensity),
                         min(255, color[1] + glow_intensity),
                         min(255, color[2] + glow_intensity))
            
            # 主条
            draw.rectangle([x, base_y - bar_height, x + self.bar_width, base_y],
                          fill=color)
            
            # 顶部高光
            if bar_height > 5:
                draw.rectangle([x, base_y - bar_height, x + self.bar_width, base_y - bar_height + 3],
                              fill=glow_color)
            
            # 反射效果
            reflection_alpha = int(100 * (1 - i / self.num_bars))
            reflection_color = (color[0] // 3, color[1] // 3, color[2] // 3)
            draw.rectangle([x, base_y + 10, x + self.bar_width, base_y + 10 + bar_height // 4],
                          fill=reflection_color)
    
    def draw_waveform_line(self, draw, t, spectrum):
        """绘制波形线"""
        colors = self.themes[self.current_theme]
        color = colors[int(t * 2) % len(colors)]
        
        center_y = self.height // 2 - 100
        amplitude = np.mean(spectrum) * 100
        
        points = []
        for i in range(100):
            x = int(i * self.width / 100)
            wave = math.sin(i * 0.1 + t * 3) * amplitude
            wave += math.sin(i * 0.05 + t * 5) * amplitude * 0.5
            y = center_y + int(wave)
            points.append((x, y))
        
        # 绘制波形线
        for i in range(len(points) - 1):
            draw.line([points[i], points[i + 1]], fill=color, width=3)
        
        # 发光效果
        for i in range(len(points) - 1):
            glow_color = (color[0] // 2, color[1] // 2, color[2] // 2)
            draw.line([points[i], points[i + 1]], fill=glow_color, width=6)
    
    def draw_particles(self, draw, t, spectrum):
        """绘制粒子"""
        avg_energy = np.mean(spectrum)
        colors = self.themes[self.current_theme]
        
        # 根据能量添加新粒子
        if avg_energy > 0.3 and len(self.particles) < self.max_particles:
            for _ in range(int(avg_energy * 5)):
                self.particles.append({
                    'x': random.randint(0, self.width),
                    'y': self.height + 10,
                    'vx': random.uniform(-1, 1),
                    'vy': random.uniform(-3, -1) * avg_energy * 5,
                    'life': random.uniform(0.5, 2.0),
                    'color': random.choice(colors),
                    'size': random.randint(2, 6)
                })
        
        # 更新和绘制粒子
        new_particles = []
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 1 / self.fps
            
            if p['life'] > 0 and 0 <= p['x'] <= self.width and p['y'] > 0:
                alpha = p['life'] / 2.0
                size = int(p['size'] * alpha)
                if size > 0:
                    color = p['color']
                    draw.ellipse([p['x'] - size, p['y'] - size,
                                 p['x'] + size, p['y'] + size],
                                fill=color)
                new_particles.append(p)
        
        self.particles = new_particles
    
    def draw_circular_visualizer(self, draw, t, spectrum):
        """绘制圆形可视化器"""
        center_x = self.width // 2
        center_y = 300
        base_radius = 80
        
        colors = self.themes[self.current_theme]
        
        # 圆形频谱
        for i, energy in enumerate(spectrum):
            angle = (i / self.num_bars) * 360 - 90
            angle_rad = math.radians(angle)
            
            radius = base_radius + energy * 150
            x = center_x + int(radius * math.cos(angle_rad))
            y = center_y + int(radius * math.sin(angle_rad))
            
            color_idx = int((i / self.num_bars) * len(colors))
            if color_idx >= len(colors):
                color_idx = len(colors) - 1
            color = colors[color_idx]
            
            # 连接线
            inner_x = center_x + int(base_radius * math.cos(angle_rad))
            inner_y = center_y + int(base_radius * math.sin(angle_rad))
            draw.line([(inner_x, inner_y), (x, y)], fill=color, width=2)
            
            # 端点
            draw.ellipse([x - 3, y - 3, x + 3, y + 3], fill=color)
        
        # 中心圆
        avg_energy = np.mean(spectrum)
        center_radius = int(base_radius * (0.8 + avg_energy * 0.4))
        color = colors[int(t) % len(colors)]
        draw.ellipse([center_x - center_radius, center_y - center_radius,
                     center_x + center_radius, center_y + center_radius],
                    outline=color, width=3)
    
    def draw_info_text(self, draw, t, spectrum):
        """绘制信息文字"""
        try:
            font = ImageFont.truetype("msyh.ttc", 20)
            small_font = ImageFont.truetype("msyh.ttc", 14)
        except:
            font = ImageFont.load_default()
            small_font = font
        
        # 标题
        title = "音乐可视化 v1 - 波形艺术"
        bbox = draw.textbbox((0, 0), title, font=font)
        x = (self.width - (bbox[2] - bbox[0])) // 2
        draw.text((x, self.height - 80), title, fill=(150, 150, 180), font=font)
        
        # 能量指示
        avg_energy = np.mean(spectrum)
        energy_text = f"能量: {avg_energy:.2f}"
        draw.text((20, 20), energy_text, fill=(100, 100, 120), font=small_font)
        
        # 主题
        theme_text = f"主题: {self.current_theme.upper()}"
        draw.text((20, 40), theme_text, fill=(100, 100, 120), font=small_font)
        
        # 时间
        time_text = f"{t:.1f}s / {self.duration}s"
        bbox = draw.textbbox((0, 0), time_text, font=small_font)
        x = self.width - (bbox[2] - bbox[0]) - 20
        draw.text((x, 20), time_text, fill=(100, 100, 120), font=small_font)
    
    def create_frame(self, frame_num):
        """创建单帧"""
        t = frame_num / self.fps
        
        # 获取频谱数据
        spectrum = self.get_frequency_spectrum(frame_num)
        
        # 创建图像
        img = Image.new("RGB", (self.width, self.height), (15, 15, 25))
        draw = ImageDraw.Draw(img)
        
        # 绘制各层
        self.draw_background(draw, t, spectrum)
        self.draw_circular_visualizer(draw, t, spectrum)
        self.draw_waveform_line(draw, t, spectrum)
        self.draw_spectrum_bars(draw, t, spectrum)
        self.draw_particles(draw, t, spectrum)
        self.draw_info_text(draw, t, spectrum)
        
        return img
    
    def create_video(self):
        """创建视频"""
        print("=" * 60)
        print("音乐可视化 v1 - 波形艺术")
        print("=" * 60)
        
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        print(f"\n[1/2] 生成 {self.total_frames} 帧...")
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
            
            if i % 60 == 0:
                print(f"  进度: {i}/{self.total_frames}")
        
        print("  帧生成完成")
        
        print("\n[2/2] 合成视频...")
        
        import subprocess
        
        output_path = os.path.join(self.output_dir, "music_visualizer.mp4")
        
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
    creator = MusicVisualizer()
    creator.create_video()
