# -*- coding: utf-8 -*-
"""
第四课：色彩情绪（公理三实例）
验证公理三：情绪源于色彩约束
"""
from PIL import Image, ImageDraw
import colorsys
from collections import Counter

MOOD_HUE_RANGES = {
    'passion':     ((0, 30), (330, 360)),
    'warm_energy': ((30, 90),),
    'calm':        ((90, 180),),
    'cool':        ((180, 270),),
    'neutral':     ((0, 360),)
}

def classify_mood(hue):
    for mood, ranges in MOOD_HUE_RANGES.items():
        for (lo, hi) in ranges:
            if lo <= hue < hi:
                return mood
    return 'neutral'

def hsv_to_rgb(h, s, v):
    r,g,b = colorsys.hsv_to_rgb(h/360, s, v)
    return (int(r*255), int(g*255), int(b*255))

def rgb_to_hue(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r/255, g/255, b/255)
    return h * 360

def generate_scheme(mood):
    """生成配色方案"""
    schemes = {
        'passion':     {'primary':(220,60,50),  'secondary':(180,40,40),  'accent':(255,200,50),  'background':(240,235,230), 'text':(30,30,30)},
        'calm':        {'primary':(50,130,90),   'secondary':(40,100,70),  'accent':(220,200,80),  'background':(230,235,240), 'text':(20,30,20)},
        'warm_energy': {'primary':(220,140,50),  'secondary':(180,100,30), 'accent':(240,70,40),    'background':(60,55,50), 'text':(240,235,225)},
    }
    return schemes.get(mood, schemes['calm'])

def render_scene(scheme, mood, fname):
    """绘制带三个物体的场景"""
    w, h = 500, 400
    img = Image.new('RGB', (w, h), scheme['background'])
    draw = ImageDraw.Draw(img)
    # 球（主色）
    draw.ellipse((40,80,200,260), fill=scheme['primary'])
    # 立方（辅色）
    draw.rectangle((230,120,360,280), fill=scheme['secondary'])
    # 三角（强调色）
    draw.polygon([(400,100),(480,100),(480,220),(440,260)], fill=scheme['accent'])
    # 文字
    draw.text((50, 290), "Mood: %s" % mood, fill=scheme['text'])
    img.save("C:/Users/Public/%s" % fname)
    print("Saved: %s" % fname)
    return img

def get_object_colors(img, scheme):
    """获取物体主色（排除背景）"""
    bg = scheme['background']
    bg_tolerance = 30
    w, h = img.size
    object_colors = []
    for y in range(h):
        for x in range(w):
            p = img.getpixel((x, y))
            # 跳过背景色
            if (abs(p[0]-bg[0])<bg_tolerance and abs(p[1]-bg[1])<bg_tolerance and abs(p[2]-bg[2])<bg_tolerance):
                continue
            object_colors.append(p)
    if not object_colors:
        return [(0,0,0)]
    # 量化统计
    def q(c): return (c[0]//32, c[1]//32, c[2]//32)
    counter = Counter(q(c) for c in object_colors)
    total = sum(counter.values())
    result = []
    for (qr,qg,qb), cnt in counter.most_common(3):
        r,g,b = qr*32+16, qg*32+16, qb*32+16
        result.append((r,g,b, cnt/total))
    return result

def luminance(rgb):
    r,g,b = [x/255.0 for x in rgb]
    r = r/12.92 if r<=0.03928 else ((r+0.055)/1.055)**2.4
    g = g/12.92 if g<=0.03928 else ((g+0.055)/1.055)**2.4
    b = b/12.92 if b<=0.03928 else ((b+0.055)/1.055)**2.4
    return 0.2126*r + 0.7152*g + 0.0722*b

def contrast_ratio(rgb1, rgb2):
    l1, l2 = luminance(rgb1), luminance(rgb2)
    return (max(l1,l2)+0.05)/(min(l1,l2)+0.05)

def evaluate(img, expected_mood, scheme):
    """验证公理三"""
    # 1. 物体颜色分析
    obj_colors = get_object_colors(img, scheme)
    primary = obj_colors[0][:3]  # 占比最大的物体颜色
    hue = rgb_to_hue(*primary)
    detected = classify_mood(hue)
    mood_ok = (detected == expected_mood)
    
    # 2. 颜色比例（物体颜色之间）
    if len(obj_colors) >= 3:
        pr, sr, ar = obj_colors[0][3], obj_colors[1][3], obj_colors[2][3]
    else:
        pr, sr, ar = obj_colors[0][3], 0, 0
    # 主色应在40-75%
    ratio_ok = 0.40 <= pr <= 0.75
    
    # 3. 对比度（主色vs背景）
    bg = scheme['background']
    cr = contrast_ratio(primary, bg)
    contrast_ok = cr >= 3.0  # 放宽到3.0（文字需要4.5，物体不需要）
    
    overall = mood_ok and ratio_ok and contrast_ok
    return {
        'primary_color': primary,
        'detected': detected,
        'hue': round(hue, 1),
        'mood_ok': mood_ok,
        'ratios': (round(pr,3), round(sr,3), round(ar,3)),
        'ratio_ok': ratio_ok,
        'contrast': round(cr, 2),
        'contrast_ok': contrast_ok,
        'passed': overall
    }

def test_mood(mood):
    print("\n" + "=" * 45)
    print("Testing: %s" % mood.upper())
    print("=" * 45)
    scheme = generate_scheme(mood)
    print("Primary: %s" % str(scheme['primary']))
    img = render_scene(scheme, mood, "lesson4_%s.png" % mood)
    info = evaluate(img, mood, scheme)
    print("  Primary color: %s" % str(info['primary_color']))
    print("  Detected mood: %s (hue=%.1f) [%s]" % (info['detected'], info['hue'], "PASS" if info['mood_ok'] else "FAIL"))
    print("  Primary ratio: %.1f%% [%s]" % (info['ratios'][0]*100, "PASS" if info['ratio_ok'] else "FAIL"))
    print("  Contrast (vs bg): %.2f [%s]" % (info['contrast'], "PASS" if info['contrast_ok'] else "FAIL"))
    print("  Overall: [%s]" % ("PASS" if info['passed'] else "FAIL"))
    return info['passed']

def main():
    print("=" * 50)
    print("Lesson 4: Color Mood (Axiom 3)")
    print("=" * 50)
    results = {}
    for mood in ['passion', 'calm', 'warm_energy']:
        results[mood] = test_mood(mood)
    print("\n" + "=" * 50)
    print("Summary:")
    for mood, ok in results.items():
        print("  %s: [%s]" % (mood.upper(), "PASS" if ok else "FAIL"))
    print("=" * 50)

if __name__ == "__main__":
    main()
