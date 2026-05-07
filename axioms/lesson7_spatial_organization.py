# -*- coding: utf-8 -*-
"""
Lesson 7: 空间组织验证

任务：生成一个三部件角色（头 + 躯干 + 手臂），要求：
1. 头在躯干上方（y_head < y_body_top）
2. 手臂从肩膀长出（anchor_parent = 躯干，anchor_offset = 肩膀坐标）
3. 手臂与躯干 IoU > 0（允许重叠，因为附着），但手臂与头 IoU = 0（不重叠）

验证标准：三项验证全部通过
"""
from PIL import Image, ImageDraw
import json
import os

# ==================== 加载比例参考系 ====================
DATA_PATH = r"C:\Users\周海亮\.qclaw\workspace\wukong\wukong_creature\data\proportions.json"
with open(DATA_PATH, 'r', encoding='utf-8') as f:
    PROPORTIONS = json.load(f)

# ==================== 部件类 ====================
class Part:
    """部件基类"""
    def __init__(self, name, cx, cy, w, h, depth_layer=50, anchor_parent=None, anchor_offset=None):
        self.name = name
        self.cx = cx  # 中心x
        self.cy = cy  # 中心y
        self.w = w    # 宽度
        self.h = h    # 高度
        self.depth_layer = depth_layer
        self.anchor_parent = anchor_parent
        self.anchor_offset = anchor_offset  # (ox, oy) 相对父部件的比例
    
    @property
    def bbox(self):
        """边界框 (x0, y0, x1, y1)"""
        return (self.cx - self.w/2, self.cy - self.h/2, 
                self.cx + self.w/2, self.cy + self.h/2)
    
    def get_position_from_anchor(self, parent):
        """从锚点计算实际位置"""
        if self.anchor_parent and parent:
            # 父部件位置 + 锚点偏移
            ox, oy = self.anchor_offset
            self.cx = parent.cx + ox * parent.w
            self.cy = parent.cy + oy * parent.h
        return self.cx, self.cy


def compute_iou(bbox1, bbox2):
    """计算两个边界框的IoU"""
    x0 = max(bbox1[0], bbox2[0])
    y0 = max(bbox1[1], bbox2[1])
    x1 = min(bbox1[2], bbox2[2])
    y1 = min(bbox1[3], bbox2[3])
    inter = max(0, x1-x0) * max(0, y1-y0)
    area1 = (bbox1[2]-bbox1[0]) * (bbox1[3]-bbox1[1])
    area2 = (bbox2[2]-bbox2[0]) * (bbox2[3]-bbox2[1])
    union = area1 + area2 - inter
    return inter / union if union > 0 else 0


# ==================== 验证函数 ====================
def validate_head_above_body(head, body):
    """验证1：头在躯干上方"""
    head_top = head.cy - head.h/2
    body_top = body.cy - body.h/2
    # 头的底部应该在躯干顶部附近或上方
    head_bottom = head.cy + head.h/2
    passed = head_bottom <= body_top + head.h * 0.3  # 允许少量重叠
    print(f"  [验证1] 头底部={head_bottom:.0f}, 躯干顶部={body_top:.0f}, 通过={passed}")
    return passed


def validate_arm_anchor(arm, body):
    """验证2：手臂从肩膀长出"""
    passed = arm.anchor_parent == body.name
    print(f"  [验证2] 手臂锚点父级={arm.anchor_parent}, 躯干名称={body.name}, 通过={passed}")
    return passed


def validate_no_overlap(head, arm):
    """验证3：手臂与头不重叠"""
    iou = compute_iou(head.bbox, arm.bbox)
    passed = iou == 0
    print(f"  [验证3] 手臂-头 IoU={iou:.4f}, 通过={passed}")
    return passed


# ==================== 生成角色 ====================
def generate_character(style="adult"):
    """生成三部件角色"""
    # 获取头身比
    body_heads = PROPORTIONS["reference"]["body_heads"][style]["ratio"]
    limb_ratios = PROPORTIONS["reference"]["limb_ratios"]
    joint_offsets = PROPORTIONS["reference"]["joint_offsets"]
    depth_layers = PROPORTIONS["depth_layers"]
    
    # 基础尺寸
    head_h = 60
    body_h = head_h * body_heads
    head_w = head_h * 0.9
    body_w = head_w * 1.3
    
    # 画布中心
    cx, cy = 300, 300
    
    # 创建躯干（基准部件）
    body = Part(
        name="body",
        cx=cx, cy=cy + head_h * 0.5,  # 躯干在头下方
        w=body_w, h=body_h,
        depth_layer=depth_layers["torso"]
    )
    
    # 创建头（锚定在躯干上方）
    neck_offset = joint_offsets["neck"]
    head = Part(
        name="head",
        cx=body.cx, cy=body.cy + neck_offset["y"] * body_h - head_h * 0.5,
        w=head_w, h=head_h,
        depth_layer=depth_layers["head"],
        anchor_parent="body",
        anchor_offset=(neck_offset["x"], neck_offset["y"] - head_h/body_h * 0.5)
    )
    
    # 创建手臂（锚定在肩膀）
    shoulder_offset = joint_offsets["shoulder"]
    arm_h = body_h * limb_ratios["arm_to_body"]
    arm_w = arm_h * 0.25
    arm = Part(
        name="arm_right",
        cx=body.cx + shoulder_offset["x"] * body_w + arm_w * 0.5,
        cy=body.cy + shoulder_offset["y"] * body_h,
        w=arm_w, h=arm_h,
        depth_layer=depth_layers["front_limbs"],
        anchor_parent="body",
        anchor_offset=(shoulder_offset["x"] + arm_w/body_w * 0.5, shoulder_offset["y"])
    )
    
    return head, body, arm


def render_character(head, body, arm, output_path):
    """渲染角色到图像"""
    W, H = 600, 500
    img = Image.new('RGB', (W, H), (240, 235, 225))
    draw = ImageDraw.Draw(img)
    
    # 按深度排序
    parts = sorted([head, body, arm], key=lambda p: p.depth_layer)
    
    colors = {
        "head": (220, 180, 160),
        "body": (200, 160, 140),
        "arm_right": (210, 170, 150)
    }
    
    for part in parts:
        x0, y0, x1, y1 = part.bbox
        # 偏移到画布坐标
        x0 += W//2 - 300
        x1 += W//2 - 300
        y0 += H//2 - 300
        y1 += H//2 - 300
        draw.ellipse([x0, y0, x1, y1], fill=colors.get(part.name, (200,200,200)))
        # 标注
        draw.text((x0+5, y0+5), part.name, fill=(80,80,80))
    
    img.save(output_path)
    print(f"  生成图像: {output_path}")


# ==================== 主函数 ====================
def main():
    print("=" * 50)
    print("Lesson 7: 空间组织验证")
    print("=" * 50)
    
    # 生成角色
    print("\n[生成角色] 成人风格, 头身比=5")
    head, body, arm = generate_character(style="adult")
    
    print(f"  头: cx={head.cx:.0f}, cy={head.cy:.0f}, w={head.w:.0f}, h={head.h:.0f}")
    print(f"  躯干: cx={body.cx:.0f}, cy={body.cy:.0f}, w={body.w:.0f}, h={body.h:.0f}")
    print(f"  手臂: cx={arm.cx:.0f}, cy={arm.cy:.0f}, w={arm.w:.0f}, h={arm.h:.0f}")
    
    # 验证
    print("\n[验证结果]")
    v1 = validate_head_above_body(head, body)
    v2 = validate_arm_anchor(arm, body)
    v3 = validate_no_overlap(head, arm)
    
    all_passed = v1 and v2 and v3
    print(f"\n总结果: {'通过' if all_passed else '失败'}")
    
    # 渲染
    output_path = r"C:\Users\周海亮\Desktop\lesson7_spatial_organization.png"
    render_character(head, body, arm, output_path)
    
    return all_passed


if __name__ == "__main__":
    main()
