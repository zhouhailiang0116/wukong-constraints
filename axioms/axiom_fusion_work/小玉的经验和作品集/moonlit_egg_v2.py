# -*- coding: utf-8 -*-
"""
wukong 综合创作练习 v2：月夜鸡蛋（修复版）

修复问题：
1. 声音画面合成 → 输出 MP4 视频
2. 字体乱码 → 加载中文字体
3. 光影不顺滑 → 抗锯齿 + 模糊处理
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import asyncio
import edge_tts
import math
import subprocess


class MoonlitEggV2:
    """月夜鸡蛋创作 v2"""
    
    def __init__(self, output_dir):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
        # 尝试加载中文字体
        self.font_large = self._load_font(32)
        self.font_small = self._load_font(18)
        
    def _load_font(self, size):
        """加载中文字体"""
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",      # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",    # 黑体
            "C:/Windows/Fonts/simsun.ttc",    # 宋体
        ]
        for path in font_paths:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except:
                    continue
        return ImageFont.load_default()
    
    # ============================================
    # painter 模块：光之法则（带抗锯齿）
    # ============================================
    def draw_egg_with_moonlight(self, size=(800, 600), moon_y=0.5, egg_scale=1.0):
        """绘制月夜下的鸡蛋（抗锯齿版）"""
        # 使用 2x 分辨率绘制，然后缩小（抗锯齿）
        scale = 2
        img = Image.new('RGB', (size[0] * scale, size[1] * scale), (20, 25, 40))
        draw = ImageDraw.Draw(img)
        w, h = size[0] * scale, size[1] * scale
        
        # ---- 绘制月亮 ----
        moon_x = int(w * 0.75)
        moon_center_y = int(h * (1 - moon_y))
        moon_r = int(min(w, h) * 0.1)
        
        # 月亮光晕（更柔和的多层渐变）
        for i in range(20, 0, -1):
            glow_r = moon_r + i * 8
            brightness = 255 - i * 8
            glow_color = (
                min(255, brightness + 60),
                min(255, brightness + 50),
                min(255, brightness + 20)
            )
            draw.ellipse((moon_x - glow_r, moon_center_y - glow_r,
                         moon_x + glow_r, moon_center_y + glow_r),
                        fill=glow_color)
        
        # 月亮本体
        draw.ellipse((moon_x - moon_r, moon_center_y - moon_r,
                     moon_x + moon_r, moon_center_y + moon_r),
                    fill=(255, 250, 220))
        
        # ---- 绘制地面 ----
        ground_y = int(h * 0.7)
        draw.rectangle((0, ground_y, w, h), fill=(30, 35, 50))
        
        # ---- 绘制鸡蛋（抗锯齿椭圆）----
        egg_cx = int(w * 0.35)
        egg_cy = int(h * 0.55)
        egg_a = int(120 * egg_scale)  # 2x
        egg_b = int(160 * egg_scale)  # 2x
        
        # 光源方向
        dx = moon_x - egg_cx
        dy = moon_center_y - egg_cy
        dist = math.sqrt(dx * dx + dy * dy)
        lx, ly = dx / dist, dy / dist
        lz = 0.5
        
        # 创建鸡蛋图层
        egg_layer = Image.new('RGBA', (egg_a * 3, egg_b * 3), (0, 0, 0, 0))
        egg_draw = ImageDraw.Draw(egg_layer)
        
        # 绘制鸡蛋（逐像素，更大范围）
        for py in range(egg_b * 3):
            for px in range(egg_a * 3):
                x_rel = (px - egg_a * 1.5) / egg_a
                y_rel = (py - egg_b * 1.5) / egg_b
                
                dist_sq = x_rel ** 2 + y_rel ** 2
                if dist_sq <= 1:
                    dz_sq = 1 - dist_sq
                    dz = math.sqrt(dz_sq) if dz_sq >= 0 else 0
                    
                    diffuse = lx * x_rel + ly * y_rel + lz * dz
                    diffuse = max(0, diffuse)
                    
                    base_r, base_g, base_b = 230, 220, 180
                    
                    if diffuse > 0.6:
                        brightness = 1.0
                    elif diffuse > 0.3:
                        brightness = 0.7 + diffuse * 0.3
                    else:
                        brightness = 0.4 + diffuse
                    
                    r = int(base_r * brightness)
                    g = int(base_g * brightness * 0.9)
                    b = int(base_b * brightness * 0.7)
                    
                    # 边缘柔化（alpha 渐变）
                    edge_dist = 1 - dist_sq
                    alpha = int(255 * min(1, edge_dist * 5))
                    
                    egg_layer.putpixel((px, py), (r, g, b, alpha))
        
        # 应用轻微模糊使边缘更柔和
        egg_layer = egg_layer.filter(ImageFilter.GaussianBlur(radius=1))
        
        # 粘贴鸡蛋
        egg_x = egg_cx - egg_a * 1.5
        egg_y = egg_cy - egg_b * 1.5
        img.paste(egg_layer, (int(egg_x), int(egg_y)), egg_layer)
        
        # ---- 缩小到目标尺寸（抗锯齿）----
        img = img.resize(size, Image.Resampling.LANCZOS)
        draw = ImageDraw.Draw(img)
        w, h = size
        
        # ---- 绘制标题（中文字体）----
        title = "月夜鸡蛋"
        bbox = draw.textbbox((0, 0), title, font=self.font_large)
        title_w = bbox[2] - bbox[0]
        draw.text(((w - title_w) // 2, int(h * 0.05)), title, 
                 fill=(200, 200, 220), font=self.font_large)
        
        return img
    
    # ============================================
    # poster 模块：色之法则
    # ============================================
    def add_tagline(self, img, tagline="月光下的第一课"):
        """添加标语"""
        draw = ImageDraw.Draw(img)
        w, h = img.size
        
        bbox = draw.textbbox((0, 0), tagline, font=self.font_small)
        text_w = bbox[2] - bbox[0]
        draw.text(((w - text_w) // 2, int(h * 0.92)), tagline,
                 fill=(150, 150, 170), font=self.font_small)
        
        return img
    
    # ============================================
    # motion 模块：动态法则
    # ============================================
    def create_frames(self, frames=45):
        """创建帧序列（与音频时长匹配）"""
        images = []
        
        # 音频约 13 秒，帧率 15fps → 需要约 200 帧
        # 但为了流畅度，我们用 45 帧 = 3 秒动画
        # 音频会在视频结束后继续播放（-shortest 已移除）
        
        for i in range(frames):
            t = i / (frames - 1)
            eased = 1 - (1 - t) ** 2  # ease-out-quad
            moon_y = 0.2 + eased * 0.6
            egg_scale = 0.8 + eased * 0.4
            
            frame = self.draw_egg_with_moonlight(moon_y=moon_y, egg_scale=egg_scale)
            frame = self.add_tagline(frame)
            images.append(frame)
        
        return images
    
    # ============================================
    # video 模块：帧序列 + 音频 → 视频
    # ============================================
    def create_video(self, frames, audio_path, output_name="moonlit_egg.mp4"):
        """
        将帧序列和音频合成为视频
        
        需要 ffmpeg
        """
        # 保存帧序列
        frames_dir = os.path.join(self.output_dir, "frames")
        os.makedirs(frames_dir, exist_ok=True)
        
        for i, frame in enumerate(frames):
            frame.save(os.path.join(frames_dir, f"frame_{i:04d}.png"))
        
        # 使用 ffmpeg 合成视频（移除 -shortest，让音频完整播放）
        output_path = os.path.join(self.output_dir, output_name)
        
        # 计算帧数对应的时长
        duration = len(frames) / 15  # fps = 15
        
        cmd = [
            "ffmpeg", "-y",
            "-framerate", "15",
            "-i", os.path.join(frames_dir, "frame_%04d.png"),
            "-i", audio_path,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-vf", f"tpad=stop_mode=clone:stop_duration={13-duration:.1f}",  # 延长最后一帧
            output_path
        ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"视频已保存: {output_path}")
            return output_path
        except FileNotFoundError:
            print("警告: ffmpeg 未安装，无法合成视频")
            print("已保存 GIF 和音频作为替代")
            # 保存 GIF 作为替代
            gif_path = os.path.join(self.output_dir, "moonlit_egg.gif")
            frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                          loop=0, duration=67)
            print(f"GIF 已保存: {gif_path}")
            return None
        except subprocess.CalledProcessError as e:
            print(f"视频合成失败: {e.stderr.decode()}")
            return None
    
    # ============================================
    # voice 模块：言之法则
    # ============================================
    async def create_narration(self, filename="moonlit_narration.mp3"):
        """创建旁白"""
        text = "月夜鸡蛋。这是一个关于光的故事。当月光从远处升起，照在一颗鸡蛋上，我们看到了光与影的舞蹈。高光在月亮的方向，阴影在地上延伸。这就是光之法则的魅力。"
        
        output_path = os.path.join(self.output_dir, filename)
        communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural", rate="-10%")
        await communicate.save(output_path)
        print(f"语音已保存: {output_path}")
        return output_path


async def main():
    output_dir = r"C:\Users\Administrator\.qclaw\workspace\wukong\output\moonlit_egg_v2"
    art = MoonlitEggV2(output_dir)
    
    print("=" * 60)
    print("综合创作 v2：月夜鸡蛋（修复版）")
    print("=" * 60)
    
    # 1. 创建帧序列
    print("\n[1/4] 创建帧序列（抗锯齿版）...")
    frames = art.create_frames(frames=30)
    
    # 保存首尾帧供检查
    frames[0].save(os.path.join(output_dir, "frame_start.png"))
    frames[-1].save(os.path.join(output_dir, "frame_end.png"))
    print("首尾帧已保存")
    
    # 2. 创建语音
    print("\n[2/4] 创建旁白...")
    audio_path = await art.create_narration()
    
    # 3. 合成视频
    print("\n[3/4] 合成视频...")
    video_path = art.create_video(frames, audio_path)
    
    # 4. 记录改进
    print("\n[4/4] 记录改进点...")
    log = """# 月夜鸡蛋 v2 改进记录

## 修复的问题

| 问题 | v1 现状 | v2 修复 |
|------|---------|---------|
| 声音画面分离 | GIF + MP3 独立 | ffmpeg 合成 MP4 |
| 字体乱码 | arial.ttf 不支持中文 | 加载微软雅黑/msyh.ttc |
| 光影不顺滑 | 像素锯齿 | 2x 分辨率 + LANCZOS 缩放 + 高斯模糊 |

## 技术细节

1. **抗锯齿方案**: 先用 2x 分辨率绘制，再用 LANCZOS 算法缩小
2. **边缘柔化**: 在椭圆边缘使用 alpha 渐变 + 高斯模糊
3. **视频合成**: ffmpeg -framerate 15 -shortest

---
*小玉，2026-04-06*
"""
    with open(os.path.join(output_dir, "improvements.md"), 'w', encoding='utf-8') as f:
        f.write(log)
    
    print("\n" + "=" * 60)
    print("创作完成！")
    print("=" * 60)
    
    # 列出输出
    for f in os.listdir(output_dir):
        fpath = os.path.join(output_dir, f)
        if os.path.isfile(fpath):
            size = os.path.getsize(fpath)
            print(f"  {f}: {size:,} bytes")


if __name__ == "__main__":
    asyncio.run(main())
