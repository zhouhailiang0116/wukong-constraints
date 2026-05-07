# wukong-constraints — 约束系统总纲

> 万物皆法则，法则皆关联。
> 约束法则本身也需要被约束，否则规则会自相矛盾。

---

## 核心口诀

```
万物皆约束
约束即骨架
理解约束 = 理解世界
应用约束 = 创造万物
约束本身也需要被约束
```

---

## 六条终极公理

### 公理一：形态源于生长约束

**表述：** 任何物体都有"生长轴线"，形态由力学平衡决定。

**法则关联：** 生物法则（wukong-creature）

### 公理二：体积源于光影约束

**表述：** 体积感来自明暗变化，光影是"法线·光线"的显式结果。

**法则关联：** 光之法则（wukong-painter）

### 公理三：情绪源于色彩约束

**表述：** 色相定调，饱和度定强度，明度定重量。

**法则关联：** 色之法则（wukong-poster）

### 公理四：结构源于布局约束

**表述：** 信息层级=视觉权重，留白规则控制视觉密度。

**法则关联：** 色之法则（wukong-poster）

### 公理六：空间边界（新增）

**表述：** 每个内容单元必须拥有独立的边界框，边界框之间不得重叠，完全位于画布之内。

**核心规则：**
```
1. 每个内容单元拥有独立的边界框（Bounding Box）
2. 边界框之间不得重叠（IoU = 0）
3. 边界框必须完全位于画布内
4. 允许嵌套，但子框不得超出父框
```

**验证函数：**
```python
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

def check_overlap(bboxes):
    """检查所有边界框对，若IoU>0则失败"""
    for i in range(len(bboxes)):
        for j in range(i+1, len(bboxes)):
            if compute_iou(bboxes[i], bboxes[j]) > 0:
                return False
    return True
```

**为何排在公理四之后、公理五之前：**
- 空间是最基础的物理约束（物理层）
- 布局在其基础上建立（空间层）
- 叙事在其约束下展开（时间层）

### 公理六补充：空间组织 = 部件坐标系 + 层次深度 + 比例参考

> 部件不是堆叠，是组织。每个部件有自己的"位置身份证"。

#### 6.1 局部坐标系（部件独立定位）

**核心规则：**
- 每个部件（头、躯干、四肢）有自己的局部坐标系，原点在部件中心或关节处
- 部件之间的位置关系通过"关节锚点"定义，而非绝对像素坐标
- 锚点格式：`(anchor_parent, anchor_offset)` — 锚定在哪个父部件上，偏移量是多少

**示例：**
```
手臂锚点 = (躯干, (0.4, -0.35))  # 肩膀位置（躯干局部坐标）
腿锚点 = (躯干, (0.35, 0.45))     # 髋部位置
```

**验证函数：**
```python
def validate_local_coordinates(parts):
    """检查部件是否通过关节锚点连接"""
    for part in parts:
        assert hasattr(part, 'anchor_parent'), f"{part.id} 缺少锚点父级"
        assert hasattr(part, 'anchor_offset'), f"{part.id} 缺少锚点偏移"
    return True
```

#### 6.2 深度层次（Z序）

**核心规则：**
- 所有部件必须分配深度层（0-100），数值越大越靠前
- 默认层次：背景(0) < 后肢(20) < 躯干(40) < 头(50) < 前肢(60) < 前景装饰(80)
- 同层部件 IoU 必须为 0；不同层允许重叠（前层覆盖后层）

**验证函数：**
```python
def validate_depth_layers(parts, layer_map):
    """检查深度层次分配是否合理"""
    for part in parts:
        layer = part.depth_layer
        assert 0 <= layer <= 100, f"{part.id} 深度层 {layer} 超出范围"
        # 允许 ±20 的偏移
        default = layer_map.get(part.type, 50)
        assert default - 20 <= layer <= default + 20
    return True
```

#### 6.3 比例参考系（头身比）

**核心规则：**
- 定义标准头身比：头部高度 = 1 单位，躯干高度 = n 单位（n 可调）
- 四肢长度相对于躯干比例：手臂 ≈ 0.8×躯干，腿 ≈ 1.2×躯干
- 关节位置（相对躯干）：肩膀 y = -0.35×躯干高度，髋部 y = 0.45×躯干高度

**头身比参考表：**
| 角色类型 | 头身比 | 适用场景 |
|---------|--------|---------|
| Q版/萌系 | 1.5~2 | 可爱、搞笑角色 |
| 正常成人 | 5~6 | 写实、严肃角色 |
| 英雄/神性 | 7~9 | 威严、强大角色 |

**验证函数：**
```python
def validate_proportions(head_h, body_h, arm_ratio, leg_ratio, target_body_heads=5, tolerance=0.1):
    """检查头身比和四肢比例"""
    assert abs(body_h / head_h - target_body_heads) <= tolerance, "头身比偏差过大"
    assert abs(arm_ratio - 0.8) <= tolerance, "手臂比例偏差过大"
    assert abs(leg_ratio - 1.2) <= tolerance, "腿部比例偏差过大"
    return True
```

---

### 公理五：叙事源于时间约束

**表述：** Hook → Body → CTA，对应心理节奏。

**法则关联：** 叙事法则（wukong-narrative）[待建立]

---

## 设计决策指南（新增）

> 知道"参数是什么"不等于知道"什么时候用什么参数"。

### 决策1：头身比的选择

| 角色类型 | 头身比 | 适用场景 | 示例 |
|---------|--------|---------|------|
| Q版/萌系 | 1.5~2 | 可爱、搞笑角色 | 八戒、儿童 |
| 正常成人 | 5~6 | 写实、严肃角色 | 唐僧、普通人类 |
| 英雄/神性 | 7~9 | 威严、强大角色 | 悟空（战斗形态）、神像 |

### 决策2：部件尺寸计算公式

- 头部宽度 = 头部高度 × 0.8（成人）或 1.0（Q版）
- 躯干宽度 = 头部宽度 × 1.2（男性）或 1.0（女性）
- 手臂长度 = 躯干高度 × 0.8
- 腿长度 = 躯干高度 × 1.2

### 决策3：关节位置（相对躯干中心）

- 肩膀：y = -0.35 × 躯干高度，x = ±0.4 × 躯干宽度
- 髋部：y = 0.45 × 躯干高度，x = ±0.35 × 躯干宽度
- 脖子：y = -0.5 × 躯干高度，x = 0

### 决策4：空间布局检查清单（生成前必查）

- [ ] 每个部件是否有关节锚点？
- [ ] 头是否在躯干上方（y坐标小）？
- [ ] 手臂是否从肩膀长出，而非从脖子？
- [ ] 腿部是否从髋部向下延伸？
- [ ] 同层部件是否互不重叠（IoU=0）？
- [ ] 深度层是否已分配？

---

## 元认知：约束法则本身的约束

```
约束是创造的工具
但约束本身也需要被约束
否则规则会自相矛盾

元规则 = 约束的边界
没有元规则 = 规则系统崩溃
```

---

## 约束链

```
生长（公理一）→ 光影（公理二）→ 色彩（公理三）
     ↓
布局（公理四）
     ↓
空间边界（公理六）← 基础约束，所有视觉元素的容器
     ↓
叙事（公理五）
```

## 伏笔：分形法则

> 比例守恒是分形自相似性在布局约束中的特例。

**分形 vs. 比例守恒：**
- 分形：整体结构在不同尺度下重复自身（如树枝、海岸线），需要递归嵌套和比例缩放
- 比例守恒：一个元素内部的布局坐标，相对于其直接父容器按比例定义，是分形的基础

**递归比例关系（本质是一阶分形）：**
```
格子布局 = 画布 × 比例
内容布局 = 格子 × 比例
文字布局 = 内容区 × 比例
```

当布局系统支持递归嵌套（格子内再分格子）时，将自然涌现分形结构。

> 注：未来可发展成分形法则——当约束系统支持无限层级的自相似嵌套时，万物可从单一公理递归生成。

---

## 智能体进化路径

```
Level 1: 模仿案例（学影子）
Level 2: 应用约束（学骨架）
Level 3: 理解约束的约束（元认知）
Level 4: 自主设计新约束
```

---

## 文件结构

```
wukong-painter/     # 光之法则（公理二）
wukong-poster/      # 色之法则（公理三+四）
wukong-creature/    # 生物法则（公理一）
wukong-human/       # 人物法则（公理七~十二）[新增]
wukong-narrative/   # 叙事法则（公理五）[待建立]
wukong-constraints/ # 约束系统总纲（公理六+总纲）
```

---

## 人物法则（公理七~十二）

> 人物不是形状的组合，是骨骼、肌肉、皮肤的层叠系统。

### 公理七：人物源于解剖约束

**表述：** 骨骼定义结构，肌肉定义轮廓，比例决定风格。

**代码骨架：**
```python
class Skeleton:
    def __init__(self, body_type="adult"):
        self.proportions = {
            "q_cute": 2.0, "child": 4.0, "adult": 6.0, 
            "hero": 7.5, "deity": 9.0,
        }
        self.joints = {...}  # 关节位置
```

### 公理八：表情源于肌肉约束

**表述：** 表情是面部肌肉的激活组合，每种情绪对应特定模式。

**代码骨架：**
```python
EXPRESSION_MUSCLES = {
    "happy": {"zygomaticus": 0.8, "orbicularis_oculi": 0.6},
    "sad": {"depressor_anguli_oris": 0.7, "frontalis": 0.2},
    ...
}
```

### 公理九：动作源于力学约束

**表述：** 重心必须在支撑面内，关节有生理运动范围。

**代码骨架：**
```python
JOINT_LIMITS = {
    "shoulder": {"flexion": (0, 180), "abduction": (0, 180)},
    "elbow": {"flexion": (0, 145)},
    ...
}
```

### 公理十：手部源于功能约束

**表述：** 手是功能工具，手势由关节角度组合定义。

**代码骨架：**
```python
GESTURES = {
    "fist": {"mcp": 90, "pip": 90, "dip": 90},
    "point": {"index_mcp": 0, "others": 90},
    ...
}
```

### 公理十一：毛发源于生长约束

**表述：** 毛发从生长点向外延伸，受风力影响飘动。

**代码骨架：**
```python
class Hair:
    def _generate_growth_points(self):
        # 在头顶区域均匀分布
        for i in range(self.density):
            angle = (i / self.density) * math.pi
            direction = angle + random.uniform(-0.3, 0.3)
```

### 公理十二：服装源于身份约束

**表述：** 服装定义角色身份，层次、颜色、配饰传递信息。

**代码骨架：**
```python
COSTUME_LAYERS = {
    "sun_wukong": ["inner_robe", "tiger_skin_skirt", "cape"],
    "accessories": ["golden_headband", "cloud_boots"],
}
```

---

## 人物法则验证

```python
def validate_human_character(config):
    violations = []
    if "skeleton" not in config: violations.append("缺少骨骼系统")
    if "face" not in config: violations.append("缺少面部系统")
    if "hands" not in config: violations.append("缺少手部系统")
    if "hair" not in config: violations.append("缺少毛发系统")
    if "costume" not in config: violations.append("缺少服装系统")
    return len(violations) == 0, violations
```

---

## 法则体系总览

| 法则 | 约束 | 公理 |
|------|------|------|
| 生物法则 | 生长约束 | 公理一 |
| 光之法则 | 光影约束 | 公理二 |
| 色之法则 | 视觉约束 | 公理三、四 |
| 空间法则 | 空间边界约束 | 公理六 |
| 叙事法则 | 时间约束 | 公理五 |
| **声之法则** | **音乐约束（生长/光影/色彩/布局/叙事/边界/自由）** | **公理十三~十九** |
| **人物法则** | **解剖/表情/动作/手部/毛发/服装** | **公理七~十二** |

---

*2026-04-06 | 道+业+小玉*


---

## 数学依赖

本模块依赖 `wukong-math` 的以下能力：

- vector (几何约束)
- interpolation (渐变约束)

```python
import sys
sys.path.insert(0, r'C:\Users\周海亮\.qclaw\workspace\wukong\wukong-math')
from core import Vec2, lerp, perlin_noise_1d  # 按需导入
```
