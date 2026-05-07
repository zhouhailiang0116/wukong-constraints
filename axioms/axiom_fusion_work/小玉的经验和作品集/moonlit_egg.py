# -*- coding: utf-8 -*-
"""
wukong 综合创作练习：月夜鸡蛋

组合法则：
- painter（光之法则）→ 鸡蛋绘制 + 月光效果
- poster（色之法则）→ 深夜冷色调
- motion（动态法则）→ 月亮升起动画
- voice（言之法则）→ 旁白解说
- memory（忆之法则）→ 记录创作过程
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import asyncio
import edge_tts
import math


class MoonlitEgg:
    """月夜鸡蛋创作"""
    
    def __init__(self, output_dir):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        
    # ============================================
    # painter 模块：光之法则
    # ============================================
    def draw_egg_with_moonlight(self, size=(800, 600), moon_y=0.5, egg_scale=1.0):
        """
        绘制月夜下的鸡蛋
        
        参数：
        - moon_y: 月亮位置（0=底部, 1=顶部）
        - egg_scale: 鸡蛋大小比例
        """
        img = Image.new('RGB', size, (20, 25, 40))  # 深夜蓝
        draw = ImageDraw.Draw(img)
        w, h = size
        
        # ---- 绘制月亮 ----
        moon_x = int(w * 0.75)
        moon_center_y = int(h * (1 - moon_y))  # moon_y=1 时月亮在顶部
        moon_r = int(min(w, h) * 0.1)
        
        # 月亮光晕（多层渐变）
        for i in range(5, 0, -1):
            glow_r = moon_r + i * 15
            alpha = 255 - i * 40
            glow_color = (200 + i * 10, 200 + i * 8, 150 + i * 5)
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
        
        # ---- 绘制鸡蛋 ----
        egg_cx = int(w * 0.35)
        egg_cy = int(h * 0.55)
        egg_a = int(60 * egg_scale)  # 椭圆宽度
        egg_b = int(80 * egg_scale)  # 椭圆高度
        
        # 光源方向（从月亮指向鸡蛋）
        dx = moon_x - egg_cx
        dy = moon_center_y - egg_cy
        dist = math.sqrt(dx * dx + dy * dy)
        lx, ly = dx / dist, dy / dist
        lz = 0.5  # 光源在上方
        
        # 绘制鸡蛋（逐像素）
        for py in range(egg_cy - egg_b, egg_cy + egg_b + 1):
            for px in range(egg_cx - egg_a, egg_cx + egg_a + 1):
                # 相对坐标
                x_rel = (px - egg_cx) / egg_a
                y_rel = (py - egg_cy) / egg_b
                
                # 椭圆内部判断
                dist_sq = x_rel ** 2 + y_rel ** 2
                if dist_sq <= 1:
                    # 法向量
                    dz_sq = 1 - dist_sq
                    dz = math.sqrt(dz_sq) if dz_sq >= 0 else 0
                    
                    # 漫反射
                    diffuse = lx * x_rel + ly * y_rel + lz * dz
                    diffuse = max(0, diffuse)
                    
                    # 月光色（偏冷）
                    base_r, base_g, base_b = 230, 220, 180
                    
                    # 高光
                    if diffuse > 0.6:
                        brightness = 1.0
                    elif diffuse > 0.3:
                        brightness = 0.7 + diffuse * 0.3
                    else:
                        brightness = 0.4 + diffuse
                    
                    r = int(base_r * brightness)
                    g = int(base_g * brightness * 0.9)
                    b = int(base_b * brightness * 0.7)
                    
                    img.putpixel((px, py), (r, g, b))
        
        # ---- 绘制鸡蛋阴影 ----
        shadow_offset_x = int(egg_a * 0.3)
        shadow_offset_y = int(egg_b * 0.2)
        shadow_ellipse = Image.new('RGBA', (egg_a * 3, egg_b), (0, 0, 0, 0))
        shadow_draw = ImageDraw.Draw(shadow_ellipse)
        shadow_draw.ellipse((0, 0, egg_a * 2, egg_b), fill=(20, 25, 35, 100))
        
        # 阴影位置（地面）
        shadow_x = egg_cx - egg_a + shadow_offset_x
        shadow_y = ground_y - egg_b // 4
        img.paste(shadow_ellipse, (shadow_x, shadow_y), shadow_ellipse)
        
        # ---- 绘制标题 ----
        try:
            title_font = ImageFont.truetype("arial.ttf", 32)
        except:
            title_font = ImageFont.load_default()
        
        title = "月夜鸡蛋"
        bbox = draw.textbbox((0, 0), title, font=title_font)
        title_w = bbox[2] - bbox[0]
        draw.text(((w - title_w) // 2, int(h * 0.05)), title, 
                 fill=(200, 200, 220), font=title_font)
        
        return img
    
    # ============================================
    # poster 模块：色之法则
    # ============================================
    def create_poster_version(self, img, tagline="月光下的第一课"):
        """添加海报元素"""
        draw = ImageDraw.Draw(img)
        w, h = img.size
        
        try:
            font_small = ImageFont.truetype("arial.ttf", 18)
        except:
            font_small = ImageFont.load_default()
        
        # 底部标语
        bbox = draw.textbbox((0, 0), tagline, font=font_small)
        text_w = bbox[2] - bbox[0]
        draw.text(((w - text_w) // 2, int(h * 0.92)), tagline,
                 fill=(150, 150, 170), font=font_small)
        
        return img
    
    # ============================================
    # motion 模块：动态法则
    # ============================================
    def create_moonrise_animation(self, frames=30):
        """创建月亮升起动画"""
        images = []
        
        for i in range(frames):
            # 月亮从底部升起（ease-out 缓动）
            t = i / (frames - 1)
            # ease-out-quad: fast start, slow end
            eased = 1 - (1 - t) ** 2
            moon_y = 0.2 + eased * 0.6  # 从0.2升到0.8
            
            # 鸡蛋也随之变大（从远景到近景）
            egg_scale = 0.8 + eased * 0.4
            
            frame = self.draw_egg_with_moonlight(moon_y=moon_y, egg_scale=egg_scale)
            frame = self.create_poster_version(frame)
            images.append(frame)
        
        return images
    
    # ============================================
    # voice 模块：言之法则
    # ============================================
    async def create_narration(self, filename="moonlit_narration.mp3"):
        """创建旁白"""
        text = """
        月夜鸡蛋。这是一个关于光的故事。
        当月光从远处升起，照在一颗鸡蛋上，
        我们看到了光与影的舞蹈。
        高光在月亮的方向，阴影在地上延伸。
        这就是光之法则的魅力。
        """
        output_path = os.path.join(self.output_dir, filename)
        communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural", rate="-10%")
        await communicate.save(output_path)
        print(f"语音已保存: {output_path}")
        return output_path
    
    # ============================================
    # memory 模块：忆之法则
    # ============================================
    def save_creation_log(self, content):
        """保存创作日志"""
        log_path = os.path.join(self.output_dir, "creation_log.md")
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"创作日志已保存: {log_path}")


async def main():
    output_dir = r"C:\Users\Administrator\.qclaw\workspace\wukong\output\moonlit_egg"
    art = MoonlitEgg(output_dir)
    
    print("=" * 60)
    print("综合创作：月夜鸡蛋")
    print("=" * 60)
    
    # 1. 创建动画
    print("\n[1/3] 创建月亮升起动画...")
    frames = art.create_moonrise_animation(frames=30)
    
    # 保存动画
    gif_path = os.path.join(output_dir, "moonlit_egg.gif")
    frames[0].save(gif_path, save_all=True, append_images=frames[1:],
                   loop=0, duration=100)
    print(f"动画已保存: {gif_path}")
    
    # 保存首尾帧
    frames[0].save(os.path.join(output_dir, "frame_start.png"))
    frames[-1].save(os.path.join(output_dir, "frame_end.png"))
    
    # 2. 创建语音
    print("\n[2/3] 创建旁白...")
    await art.create_narration()
    
    # 3. 记录创作日志
    print("\n[3/3] 记录创作过程...")
    log = """# 月夜鸡蛋创作日志

## 使用的法则

| 法则 | 应用 |
|------|------|
| painter | 鸡蛋绘制、月光效果、阴影 |
| poster | 深夜冷色调、标题设计 |
| motion | 月亮升起动画（ease-out缓动） |
| voice | 旁白解说 |
| memory | 本创作日志 |

## 创作过程

1. 确定主题：月夜鸡蛋（一个鸡蛋在月光下的故事）
2. 选择色调：深夜蓝 + 月光黄（冷色调）
3. 设计动画：月亮从画面底部升起，鸡蛋随之变大
4. 添加旁白：解说光之法则的体现

## 待改进

- [ ] 阴影投射不够自然
- [ ] 月亮光晕效果可以更柔和
- [ ] 鸡蛋的材质感不够强
- [ ] 动画可以加入更多细节（如星星闪烁）

---
*小玉，2026-04-06*
"""
    art.save_creation_log(log)
    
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
