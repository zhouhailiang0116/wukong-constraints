# -*- coding: utf-8 -*-
"""
wukong 综合创作：AI学画画

组合法则：
- painter（光之法则）→ 静物绘制
- poster（色之法则）→ 标题设计
- motion（动态法则）→ 动画效果
- voice（言之法则）→ 语音解说
"""

from PIL import Image, ImageDraw, ImageFont
import os
import asyncio
import edge_tts


class ComprehensiveArt:
    """综合艺术创作"""

    def __init__(self, output_dir):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    # ============================================
    # painter 模块：光之法则
    # ============================================
    def draw_egg(self, size=(400, 300), light_dir=(0.5, -0.7, 0.5)):
        """绘制鸡蛋（五调子）"""
        img = Image.new('RGB', size, (255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        w, h = size
        cx, cy = w // 2, h // 2
        
        # 鸡蛋参数
        a, b = 80, 100  # 椭圆参数
        
        for y in range(h):
            for x in range(w):
                # 相对坐标
                x_rel = (x - cx) / a
                y_rel = (y - cy) / b
                
                # 椭圆内部判断
                dist = x_rel ** 2 + y_rel ** 2
                if dist <= 1:
                    # 法向量（简化）
                    dz_sq = 1 - dist
                    dz = dz_sq ** 0.5 if dz_sq >= 0 else 0
                    
                    # 漫反射
                    lx, ly, lz = light_dir
                    diffuse = lx * x_rel + ly * y_rel + lz * dz
                    diffuse = max(0, diffuse)
                    
                    # 五调子
                    if diffuse > 0.7:
                        brightness = 255  # 高光
                    elif diffuse > 0.45:
                        brightness = 220  # 亮
                    elif diffuse > 0.2:
                        brightness = 180  # 灰
                    else:
                        brightness = 140  # 暗
                    
                    # 基础色（鸡蛋黄）
                    r, g, b_val = int(brightness * 0.95), int(brightness * 0.85), int(brightness * 0.6)
                    img.putpixel((x, y), (r, g, b_val))
        
        return img
    
    # ============================================
    # poster 模块：色之法则
    # ============================================
    def add_title(self, img, title="AI学画画", subtitle="从光之法则开始"):
        """添加标题（三段式布局）"""
        draw = ImageDraw.Draw(img)
        w, h = img.size
        
        try:
            title_font = ImageFont.truetype("arial.ttf", 36)
            subtitle_font = ImageFont.truetype("arial.ttf", 20)
        except:
            title_font = ImageFont.load_default()
            subtitle_font = ImageFont.load_default()
        
        # 标题位置（上方15%）
        title_y = int(h * 0.08)
        subtitle_y = int(h * 0.15)
        
        # 绘制背景条
        draw.rectangle((0, 0, w, int(h * 0.2)), fill=(40, 40, 40))
        
        # 绘制标题
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_w = bbox[2] - bbox[0]
        draw.text(((w - title_w) // 2, title_y), title, fill=(255, 255, 255), font=title_font)
        
        bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
        subtitle_w = bbox[2] - bbox[0]
        draw.text(((w - subtitle_w) // 2, subtitle_y), subtitle, fill=(200, 200, 200), font=subtitle_font)
        
        return img
    
    # ============================================
    # motion 模块：动态法则
    # ============================================
    def create_animation(self, frames, filename="combined.gif", fps=12):
        """创建动画"""
        if len(frames) > 1:
            output_path = os.path.join(self.output_dir, filename)
            frames[0].save(output_path, save_all=True, append_images=frames[1:],
                          loop=0, duration=int(1000 / fps))
            print(f"动画已保存: {output_path}")
        return frames
    
    # ============================================
    # voice 模块：言之法则
    # ============================================
    async def create_voice(self, text, filename="narration.mp3"):
        """创建语音"""
        output_path = os.path.join(self.output_dir, filename)
        communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural", rate="+0%")
        await communicate.save(output_path)
        print(f"语音已保存: {output_path}")
        return output_path


async def create_comprehensive_art():
    """综合创作"""
    output_dir = r"C:\Users\Administrator\.qclaw\workspace\wukong\output\comprehensive"
    art = ComprehensiveArt(output_dir)
    
    print("=" * 50)
    print("综合创作：AI学画画")
    print("=" * 50)
    
    # 1. 创建不同光照的鸡蛋帧
    print("\n[1/4] 绘制静物（光之法则）")
    frames = []
    light_dirs = [
        (0.5, -0.7, 0.5),   # 左上
        (0.0, -0.7, 0.7),   # 正上
        (-0.5, -0.7, 0.5),  # 右上
    ]
    
    for i, light_dir in enumerate(light_dirs):
        egg = art.draw_egg(light_dir=light_dir)
        egg = art.add_title(egg, title="AI学画画", subtitle=f"光源方向 {i+1}")
        frames.append(egg)
    
    # 2. 创建动画
    print("[2/4] 生成动画（动态法则）")
    art.create_animation(frames, filename="light_study.gif", fps=2)
    
    # 3. 创建语音解说
    print("[3/4] 生成语音（言之法则）")
    narration = "AI学画画，从光之法则开始。今天我们学习光源方向如何影响物体的立体感。"
    await art.create_voice(narration, filename="light_narration.mp3")
    
    # 4. 保存单帧
    print("[4/4] 保存代表作")
    frames[0].save(os.path.join(output_dir, "light_study_cover.png"))
    
    print("\n" + "=" * 50)
    print("综合创作完成！")
    print("=" * 50)
    
    # 列出输出
    for f in os.listdir(output_dir):
        fpath = os.path.join(output_dir, f)
        size = os.path.getsize(fpath)
        print(f"  {f}: {size} bytes")


if __name__ == "__main__":
    asyncio.run(create_comprehensive_art())
