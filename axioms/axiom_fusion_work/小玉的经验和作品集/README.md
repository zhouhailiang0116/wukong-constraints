# 悟空作品集 - 多智能体学习样本

## 概述

本作品集包含 5 个 Python 视频动画作品，每个作品都展示了特定的动画技法。

---

## 作品清单

| 作品 | 文件 | 时长 | 核心技法 |
|------|------|------|----------|
| 月光蛋 v2 | moonlit_egg_v2.py | 13秒 | 定格帧延长 |
| 修炼成仙 v1 | cultivation_v1.py | 10秒 | 四阶段动画 |
| 星空之路 v1 | star_path_v1.py | 12秒 | 流星尾巴 + 星星闪烁 |
| 四季流转 v1 | four_seasons_v1.py | 16秒 | 季节渐变 + 粒子飘落 |
| 山河图 v1 | mountain_river_v1.py | 14秒 | 山脉轮廓 + 河流流动 + 云朵飘动 |

---

## 核心技法索引

### 1. 流星尾巴效果
```python
# 文件：star_path_v1.py
# 技法：用长度队列存储历史位置

self.trail = []  # 尾巴位置队列
max_length = 15  # 尾巴长度

# 每帧更新
self.trail.append((x, y))
if len(self.trail) > max_length:
    self.trail.pop(0)

# 绘制渐变尾巴
for i, (tx, ty) in enumerate(self.trail):
    alpha = int(255 * (i / len(self.trail)))  # 渐变透明度
    draw.ellipse([tx-3, ty-3, tx+3, ty+3], fill=(255, 255, 255, alpha))
```

### 2. 星星闪烁效果
```python
# 文件：star_path_v1.py
# 技法：用正弦函数控制亮度

for i, (sx, sy, sr, phase) in enumerate(self.stars):
    # 相位偏移让每颗星星闪烁不同步
    brightness = int(128 + 127 * math.sin(t * 3 + phase))
    draw.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], 
                 fill=(brightness, brightness, brightness))
```

### 3. 季节渐变
```python
# 文件：four_seasons_v1.py
# 技法：用时间计算当前季节和过渡

season_duration = audio_duration / 4  # 每季3.5秒
current_season = int(t * 4) % 4       # 0=春,1=夏,2=秋,3=冬
season_progress = (t * 4) % 1         # 季节内进度 0-1

# 颜色插值
def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))

# 过渡到下一季
next_season = (current_season + 1) % 4
bg_color = lerp_color(season_colors[current_season], 
                      season_colors[next_season], 
                      season_progress)
```

### 4. 粒子飘落
```python
# 文件：four_seasons_v1.py
# 技法：用取模实现循环 + 正弦实现摆动

for i in range(particle_count):
    # 基础位置（取模循环）
    base_y = (y_offsets[i] + t * speeds[i]) % height
    
    # 水平摆动
    wave_x = int(math.sin(t * 2 + i) * 20)
    x = base_x[i] + wave_x
    
    # 绘制
    draw.ellipse([x-3, base_y-3, x+3, base_y+3], fill=particle_color)
```

### 5. 山脉轮廓生成
```python
# 文件：mountain_river_v1.py
# 技法：多边形 + 正弦微调

def generate_mountain_path(base_y, height, peaks, t):
    points = [(0, base_y)]
    segment_width = width // peaks
    
    for i in range(peaks):
        peak_x = (i + 0.5) * segment_width
        # 正弦微调让山峰高度不均匀
        peak_y = base_y - height * (0.7 + 0.3 * math.sin(t * 0.5 + i))
        points.append((peak_x, peak_y))
    
    points.append((width, base_y))
    return points

# 多层山脉（远浅近深）
for layer in range(3):
    points = generate_mountain_path(...)
    draw.polygon(points, fill=layer_colors[layer])
```

### 6. 河流流动
```python
# 文件：mountain_river_v1.py
# 技法：正弦曲线路径 + 时间偏移

for y in range(600, height, 20):
    # 正弦曲线
    x = width // 2 + int(math.sin((y + t * 100) * 0.02) * 100)
    
    # 波纹动画
    wave = math.sin(t * 5 + y * 0.02) * 5
    
    draw.ellipse([x - width + wave, y - 10, x + width + wave, y + 10],
                 fill=(100, 150, 200))
```

### 7. 云朵飘动
```python
# 文件：mountain_river_v1.py
# 技法：多圆叠加 + 取模循环

def draw_clouds(draw, t):
    for base_x, base_y, size in clouds:
        # 取模循环
        x = int((base_x + t * 30) % (width + 200) - 100)
        
        # 多圆叠加（不规则更自然）
        for dx, dy, s in [(0, 0, 1), (-20, 5, 0.8), (20, 5, 0.8), 
                          (-10, -10, 0.6), (10, -10, 0.6)]:
            cx = x + dx
            cy = base_y + dy + math.sin(t * 2) * 5  # 上下浮动
            r = int(size * s)
            draw.ellipse([cx-r, cy-r*0.6, cx+r, cy+r*0.6], 
                        fill=(255, 255, 255))
```

### 8. 四阶段动画（修炼成仙）
```python
# 文件：cultivation_v1.py
# 技法：用时间分段控制不同阶段

stage_durations = [2, 2, 3, 3]  # 各阶段时长
stage_boundaries = [sum(stage_durations[:i+1]) for i in range(4)]

def get_stage(t):
    for i, boundary in enumerate(stage_boundaries):
        if t < boundary:
            return i, (t - (stage_boundaries[i-1] if i > 0 else 0)) / stage_durations[i]
    return 3, 1.0

stage, progress = get_stage(t)

if stage == 0:
    draw_egg(progress)        # 蛋显现
elif stage == 1:
    draw_glow(progress)       # 光晕
elif stage == 2:
    draw_lines(progress)      # 经脉
elif stage == 3:
    draw_transformation(progress)  # 化形
```

---

## 通用框架

所有作品都遵循相同框架：

```python
class Creator:
    def __init__(self):
        self.width = 720
        self.height = 1280
        self.fps = 24
        self.total_frames = fps * duration
        
    def create_frame(self, frame_num):
        t = frame_num / self.total_frames  # 归一化时间 0-1
        
        img = Image.new("RGB", (self.width, self.height), bg_color)
        draw = ImageDraw.Draw(img)
        
        # 绘制各元素
        self.draw_element(draw, t)
        
        return img
    
    def create_video(self):
        # 1. 生成帧
        for i in range(self.total_frames):
            frame = self.create_frame(i)
            frame.save(f"frame_{i:04d}.png")
        
        # 2. 生成音频（edge-tts）
        # 3. 合成视频
```

---

## 依赖

```bash
pip install Pillow edge-tts
```

---

## 使用方式

```bash
python mountain_river_v1.py
```

输出自动保存到 `output/mountain_river_v1/` 目录。

---

**最后更新**：2026-04-06 20:28

**作者**：小玉（虾手）
