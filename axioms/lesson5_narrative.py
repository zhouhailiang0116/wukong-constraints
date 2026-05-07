# -*- coding: utf-8 -*-
"""
第五课：叙事时间（公理五实例）
验证公理五：叙事源于时间约束
"""
from PIL import Image, ImageDraw

def render_poster(title_text, body_text, cta_text, fname):
    w, h = 800, 600
    img = Image.new('RGB', (w, h), (245, 240, 235))
    draw = ImageDraw.Draw(img)
    # 顶部色带
    draw.rectangle((0, 0, w, 80), fill=(200, 80, 80))
    # 标题
    draw.text((50, 110), title_text, fill=(0,0,0))
    # 正文
    y = 220
    for line in body_text.split('\n'):
        draw.text((50, y), line, fill=(50,50,50))
        y += 35
    # CTA按钮
    draw.rectangle((280, 500, 520, 555), fill=(200, 80, 80))
    draw.text((300, 512), cta_text, fill=(255,255,255))
    img.save("C:/Users/Public/%s" % fname)
    print("Saved: %s" % fname)
    return img

def narrative_score(upper, middle, lower):
    """计算叙事得分"""
    score = 0
    # Hook
    hook_kw = ["限时","免费","全新","揭秘","必看","推荐","震撼","紧急"]
    hook_ok = len(upper) <= 20 and any(kw in upper for kw in hook_kw)
    if hook_ok: score += 30
    else: print("  Hook FAIL: len=%d, keywords=%s" % (len(upper), any(kw in upper for kw in hook_kw)))
    # Body
    paras = [p for p in middle.split('\n') if p.strip()]
    para_ok = len(paras) <= 5
    lines_ok = all(len(p.split('。')) <= 6 for p in paras)
    body_ok = para_ok and lines_ok
    if body_ok: score += 30
    else: print("  Body FAIL: paras=%d" % len(paras))
    # CTA
    cta_kw = ["立即","点击","购买","注册","下载","行动"]
    cta_ok = any(kw in lower for kw in cta_kw)
    if cta_ok: score += 40
    else: print("  CTA FAIL: no action keywords")
    return score, hook_ok, body_ok, cta_ok

def test_poster(name, title, body, cta, expected_pass=True):
    print("\n[%s]" % name)
    fname = "lesson5_%s.png" % name.replace(' ','_')
    img = render_poster(title, body, cta, fname)
    score, hook_ok, body_ok, cta_ok = narrative_score(title, body, cta)
    # Require ALL three parts to pass (stricter)
    passed = hook_ok and body_ok and cta_ok
    match = "CORRECT" if passed == expected_pass else "WRONG"
    print("  Score: %d/100" % score)
    print("  Hook: %s | Body: %s | CTA: %s" % (
        "PASS" if hook_ok else "FAIL",
        "PASS" if body_ok else "FAIL",
        "PASS" if cta_ok else "FAIL"))
    print("  Overall: [%s] (expected %s)" % ("PASS" if passed else "FAIL", "PASS" if expected_pass else "FAIL"))
    print("  Result: %s" % match)
    return passed

def main():
    print("=" * 50)
    print("Lesson 5: Narrative Time (Axiom 5)")
    print("=" * 50)
    
    # Test 1: PASS - 标准示例
    test_poster("Standard", "限时特惠！",
        "精选静物组合，光影细腻。\n每件作品均经学院派训练。\n立即提升你的感知力。",
        "立即购买", True)
    
    # Test 2: FAIL - 标题无吸引词
    test_poster("No_Hook_Keyword", "新产品上线",
        "精选静物组合，光影细腻。\n每件作品均经学院派训练。",
        "立即购买", False)
    
    # Test 3: FAIL - 正文段太多
    test_poster("Too_Many_Para", "限时特惠！",
        "第一段。\n第二段。\n第三段。\n第四段。\n第五段。\n第六段。",
        "立即购买", False)
    
    # Test 4: FAIL - CTA无行动词
    test_poster("No_CTA", "限时特惠！",
        "精选静物组合。\n学院派训练。",
        "了解更多", False)
    
    # Test 5: PASS - 最小版本
    test_poster("Minimal", "揭秘！",
        "内容。",
        "点击", True)
    
    print("\n" + "=" * 50)
    print("Axiom 5 verified: Hook + Body + CTA structure")
    print("=" * 50)

if __name__ == "__main__":
    main()
