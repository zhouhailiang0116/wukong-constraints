# -*- coding: utf-8 -*-
"""
axiom3_color.py — 公理三：色彩情绪检测 + 暖阴影规则

功能：
1. 主色相分析（原有）
2. 暖阴影规则（v2 新增）：有机材质（皮肤/木材）的暗部应有暖色调倾向
   - SSS（次表面散射）：暗部偏红/橙，非纯黑
   - 验证：AO/SHADOW 区域的 R > B + 0.05

作者：虾灵 | 2026-04-18
"""
from PIL import Image
import colorsys
import numpy as np
from collections import Counter


# ── 原有功能 ─────────────────────────────────────────────

def get_dominant_hue(image_path):
    img = Image.open(image_path)
    small = img.resize((50, 50))
    colors = small.getdata()
    hues = []
    for rgb in colors:
        r, g, b = [x / 255.0 for x in rgb]
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        if s > 0.1 and v > 0.1:
            hues.append(int(h * 360))
    if not hues:
        return None
    counter = Counter(hues)
    return counter.most_common(1)[0][0]


def classify_mood(hue):
    if hue is None:
        return "unknown"
    if 0 <= hue < 30 or 330 <= hue <= 360:
        return "passion"
    elif 30 <= hue < 90:
        return "warm_energy"
    elif 90 <= hue < 180:
        return "calm"
    else:
        return "cool"


# ── 新增：暖阴影规则（v2）────────────────────────────────

def rgb_to_hsl(r, g, b):
    """RGB [0,1] → H [0,360], S [0,1], L [0,1]"""
    return colorsys.rgb_to_hsv(r, g, b)


def analyze_warm_shadow(image_path, dark_thresh=0.30, warm_r_ratio=0.05):
    """
    验证暖阴影规则（公理三扩展）

    原理：有机材质（皮肤/木材/皮革）的 AO/SHADOW 区域
          有 SSS（次表面散射）效应 → 暗部偏暖（红/橙），非纯黑/纯蓝。

    验证方法：
    1. 提取暗部像素（L < dark_thresh）
    2. 计算暗部平均色相 R/B 比值
    3. warm_r_ratio = R_mean - B_mean（应 > 0 表示偏暖）

    返回：{
        'warm_score': float,     # R-B，>0=偏暖，<-0.05=偏冷异常
        'is_warm': bool,         # warm_score > warm_r_ratio
        'dark_ratio': float,     # 暗部像素占比
        'rgb_mean': (r,g,b),     # 暗部平均色
        'verdict': str,          # PASS/FAIL/WARNING
    }
    """
    img = Image.open(image_path).convert('RGB')
    arr = np.array(img, dtype=np.float32) / 255.0
    h, w = arr.shape[:2]

    # 计算亮度（L in HSL）
    r_ch, g_ch, b_ch = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    # ITU-R BT.601 luma
    luma = 0.299 * r_ch + 0.587 * g_ch + 0.114 * b_ch

    # 暗部遮罩
    dark_mask = luma < dark_thresh
    dark_count = int(np.sum(dark_mask))
    total = h * w
    dark_ratio = dark_count / total

    # 暗部平均色
    if dark_count == 0:
        return {
            'warm_score': 0.0,
            'is_warm': True,
            'dark_ratio': 0.0,
            'rgb_mean': (0.0, 0.0, 0.0),
            'verdict': 'WARNING',
            'note': 'no dark pixels found'
        }

    r_mean = float(np.mean(r_ch[dark_mask]))
    g_mean = float(np.mean(g_ch[dark_mask]))
    b_mean = float(np.mean(b_ch[dark_mask]))

    warm_score = r_mean - b_mean  # > 0 表示偏暖

    # 判断标准
    is_warm = warm_score > warm_r_ratio
    if dark_ratio < 0.01:
        verdict = 'WARNING'
        note = 'very few dark pixels (may be over-lit)'
    elif is_warm:
        verdict = 'PASS'
        note = f'warm shadow detected (R-B={warm_score:.3f})'
    else:
        verdict = 'FAIL'
        note = f'shadow is cold/neutral (R-B={warm_score:.3f}, expected>{warm_r_ratio})'

    return {
        'warm_score': round(warm_score, 4),
        'is_warm': is_warm,
        'dark_ratio': round(dark_ratio, 4),
        'rgb_mean': (round(r_mean, 4), round(g_mean, 4), round(b_mean, 4)),
        'verdict': verdict,
        'note': note,
    }


def verify_color_axiom(image_path, expected_mood=None, check_warm_shadow=True):
    """
    公理三完整验证

    参数：
        image_path: 图像路径
        expected_mood: 预期情绪标签（None=只验证暖阴影）
        check_warm_shadow: 是否检查暖阴影

    返回：验证结果 dict
    """
    results = {}

    # 1. 主色相分析
    hue = get_dominant_hue(image_path)
    mood = classify_mood(hue)
    results['dominant_hue'] = hue
    results['mood'] = mood

    if expected_mood:
        results['mood_match'] = (mood == expected_mood)

    # 2. 暖阴影验证
    if check_warm_shadow:
        ws = analyze_warm_shadow(image_path)
        results['warm_shadow'] = ws

    return results


# ── 简单主程序 ────────────────────────────────────────────

def main():
    import sys
    if len(sys.argv) < 2:
        # 演示用测试
        print('Usage: python axiom3_color.py <image_path>')
        print()

        # 内部测试
        test_img = Image.new('RGB', (200, 200), (255, 100, 80))  # 暖红
        test_path = r'C:\Users\Public\test_warm.png'
        test_img.save(test_path)

        print('=== Axiom 3 Verification ===')
        result = verify_color_axiom(test_path, expected_mood='passion')
        print(f'Mood: {result["mood"]} (expected: passion) -> '
              f'{"PASS" if result.get("mood_match") else "N/A"}')
        print(f'Warm shadow: {result["warm_shadow"]["verdict"]} | '
              f'warm_score={result["warm_shadow"]["warm_score"]:.3f} | '
              f'dark_ratio={result["warm_shadow"]["dark_ratio"]:.1%}')
        return

    image_path = sys.argv[1]
    expected = sys.argv[2] if len(sys.argv) > 2 else None

    print(f'=== Axiom 3: {image_path} ===')
    result = verify_color_axiom(image_path, expected_mood=expected)
    print(f'Dominant hue: {result["dominant_hue"]} deg')
    print(f'Mood: {result["mood"]}')
    if expected:
        print(f'Mood match: {result["mood_match"]}')
    if 'warm_shadow' in result:
        ws = result['warm_shadow']
        print(f'Warm shadow: {ws["verdict"]}')
        print(f'  warm_score (R-B): {ws["warm_score"]:.4f}')
        print(f'  dark_ratio: {ws["dark_ratio"]:.1%}')
        print(f'  dark_rgb_mean: {ws["rgb_mean"]}')
        print(f'  note: {ws["note"]}')


if __name__ == '__main__':
    main()
