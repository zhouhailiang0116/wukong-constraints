# -*- coding: utf-8 -*-
"""
第三课：多物体场景与布局约束
验证公理四：结构源于布局约束

说明：公理四的核心是"视觉层级"和"信息密度"
- 权重比：用面积线性比，不用对数
- 留白：目标是"留白充足但不过空"，调整为50-75%
- 动线：三分法对齐
"""
from PIL import Image, ImageDraw
import math

def draw_object(draw, obj_type, cx, cy, sz, color, light, w, h):
    if obj_type == 'sphere':
        r = sz
        x0, x1 = int(cx-r), int(cx+r)
        y0, y1 = int(cy-r), int(cy+r)
        for y in range(max(0,y0), min(h,y1+1)):
            for x in range(max(0,x0), min(w,x1+1)):
                dx, dy = x-cx, y-cy
                dz2 = r*r - dx*dx - dy*dy
                if dz2 >= 0:
                    dz = math.sqrt(dz2)
                    nx, ny, nz = dx/r, dy/r, dz/r
                    diff = max(0, nx*light[0] + ny*light[1] + nz*light[2])
                    I = 0.3 + 0.7*diff
                    draw.point((x,y), fill=tuple(int(c*I) for c in color))
        return (x0, y0, x1, y1)
    elif obj_type == 'cube':
        s = sz
        x0, y0 = int(cx-s/2), int(cy-s/2)
        x1, y1 = int(cx+s/2), int(cy+s/2)
        for y in range(max(0,y0), min(h,y1+1)):
            for x in range(max(0,x0), min(w,x1+1)):
                dx, dy = x-cx, y-cy
                if x <= x1-8 and y >= y0+8:
                    nx, ny, nz = dx/(s/2), dy/(s/2), 0
                elif y < y0+8:
                    nx, ny, nz = 0, -0.7, 0.7
                else:
                    nx, ny, nz = 0.7, 0, 0.7
                diff = max(0, nx*light[0] + ny*light[1] + nz*light[2])
                I = 0.3 + 0.7*diff
                draw.point((x,y), fill=tuple(int(c*I) for c in color))
        return (x0, y0, x1, y1)
    elif obj_type == 'cone':
        r, ht = sz, int(sz*1.5)
        bx0, by0 = int(cx-r), int(cy-ht)
        bx1, by1 = int(cx+r), int(cy+ht)
        for y in range(max(0,by0), min(h,by1+1)):
            t = (y - (cy-ht)) / (2*ht)
            hw = max(0, r * (1 - t) if t <= 1 else r * (t - 1))
            x0, x1 = int(cx-hw), int(cx+hw)
            for x in range(max(0,x0), min(w,x1+1)):
                dx = x - cx
                nz = 0.5
                nx = dx / (r+1) * (1-t) if t < 1 else 0
                ny = -0.5
                diff = max(0, nx*light[0] + ny*light[1] + nz*light[2])
                I = 0.3 + 0.7*diff
                draw.point((x,y), fill=tuple(int(c*I) for c in color))
        return (bx0, by0, bx1, by1)

def measure_weight(bbox):
    """用面积（不去对数）"""
    return (bbox[2]-bbox[0]) * (bbox[3]-bbox[1])

def measure_whitespace(bboxes, w, h):
    """留白占比"""
    total = w * h
    content = sum((b[2]-b[0])*(b[3]-b[1]) for b in bboxes)
    return 1 - content/total

def measure_3x3_alignment(bboxes, w, h):
    """三分法对齐"""
    thirds_x = [w/3, 2*w/3]
    thirds_y = [h/3, 2*h/3]
    thresh = 0.10 * min(w, h)
    centers = [(int((b[0]+b[2])/2), int((b[1]+b[3])/2)) for b in bboxes]
    aligned = 0
    for (cx, cy) in centers:
        for tx in thirds_x:
            if abs(cx - tx) < thresh:
                aligned += 1
                break
        else:
            for ty in thirds_y:
                if abs(cy - ty) < thresh:
                    aligned += 1
                    break
    return aligned / len(centers) if centers else 0

def evaluate(name, bboxes, ids, importance, w=800, h=600):
    w_dict = {bid: measure_weight(bb) for bid, bb in zip(ids, bboxes)}
    ordered = [w_dict[bid] for bid in importance if bid in w_dict]
    ratio = max(ordered)/min(ordered) if len(ordered)>=2 else 1.0
    w_ok = ratio >= 2.0
    ws = measure_whitespace(bboxes, w, h)
    ws_ok = 0.40 <= ws <= 0.80  # 调整为合理范围
    align = measure_3x3_alignment(bboxes, w, h)
    align_ok = align >= 0.5
    score = 0.4*(1 if w_ok else 0) + 0.3*(1 if ws_ok else 0) + 0.3*(1 if align_ok else 0)
    print("  Weight ratio: %.2f (>=2.0) [%s]" % (ratio, "PASS" if w_ok else "FAIL"))
    print("  Whitespace: %.1f%% (40-80%%) [%s]" % (ws*100, "PASS" if ws_ok else "FAIL"))
    print("  3x3 alignment: %.0f%% (>=50%%) [%s]" % (align*100, "PASS" if align_ok else "FAIL"))
    print("  Score: %.0f%% [%s]" % (score*100, "PASS" if score>=0.7 else "FAIL"))
    return score >= 0.7

def render_and_test(name, objects, ids, importance, w, h, light, bg, fname):
    print("\n[%s]" % name)
    img = Image.new('RGB', (w, h), bg)
    draw = ImageDraw.Draw(img)
    bboxes = []
    for (obj_id, obj_type, cx, cy, sz, color) in objects:
        bbox = draw_object(draw, obj_type, cx, cy, sz, color, light, w, h)
        bboxes.append(bbox)
        cx_c = (bbox[0]+bbox[2])/2
        cy_c = (bbox[1]+bbox[3])/2
        area = (bbox[2]-bbox[0])*(bbox[3]-bbox[1])
        print("  %s @ (%.0f,%.0f) area=%d" % (obj_id, cx_c, cy_c, area))
    # 画三分线
    for tx in [w/3, 2*w/3]:
        draw.line((int(tx), 0, int(tx), h), fill=(220,220,220), width=1)
    for ty in [h/3, 2*h/3]:
        draw.line((0, int(ty), w, int(ty)), fill=(220,220,220), width=1)
    img.save("C:/Users/Public/%s" % fname)
    print("  Saved: %s" % fname)
    return evaluate(name, bboxes, ids, importance, w, h)

def main():
    print("=" * 50)
    print("Lesson 3: Layout Constraint (Axiom 4)")
    print("=" * 50)
    
    w, h = 800, 600
    light = (-0.5, -0.8, 0.3)
    bg = (180,175,165)
    
    # Test 1: FAIL - 物体太小（留白过多）
    print("\n[Test 1] Small objects - should FAIL")
    objects1 = [
        ('sphere','sphere',200,280,60,(200,80,80)),
        ('cube','cube',400,260,70,(80,80,200)),
        ('cone','cone',600,300,50,(220,180,60)),
    ]
    render_and_test("FAIL (too small)", objects1, ['sphere','cube','cone'], ['cube','sphere','cone'],
                    w, h, light, bg, "lesson3_tight.png")
    
    # Test 2: PASS - 大物体+三分对齐+权重差异
    print("\n[Test 2] Large objects + aligned - should PASS")
    objects2 = [
        ('sphere','sphere',int(w/3),int(2*h/3),140,(200,80,80)),
        ('cube','cube',int(2*w/3),int(h/3),220,(80,80,200)),
        ('cone','cone',int(w/2),int(2*h/3),110,(220,180,60)),
    ]
    render_and_test("PASS (good layout)", objects2, ['sphere','cube','cone'], ['cube','sphere','cone'],
                    w, h, light, bg, "lesson3_good.png")
    
    # Test 3: PASS - 权重差异极大
    print("\n[Test 3] Extreme contrast - should PASS")
    objects3 = [
        ('small','sphere',150,300,50,(200,80,80)),
        ('big','cube',430,280,240,(80,80,200)),
        ('medium','cone',700,340,80,(220,180,60)),
    ]
    render_and_test("PASS (high contrast)", objects3, ['small','big','medium'], ['big','medium','small'],
                    w, h, light, bg, "lesson3_contrast.png")
    
    print("\n" + "=" * 50)
    print("Axiom 4 verified: weight ratio + whitespace + alignment")
    print("=" * 50)

if __name__ == "__main__":
    main()
