# wukong-constraints

> 裁判公理体系（验证层）— 生成图像后验证 PASS/FAIL

## 目录结构

```
axioms/
  axiom1_growth.py    — 公理1：生长法则
  axiom2_light.py     — 公理2：光影法则
  axiom3_color.py     — 公理3：色彩法则
  axiom4_boundary.py  — 公理4：边界法则
  axiom5_narrative.py — 公理5：叙事法则
  axiom6_freedom.py   — 公理6：自由法则
  axiom7_causal.py    — 公理7：因果法则
  axiom8_causal.py    — 公理8：因果法则（扩展）
core/
  axiom_loader.py     — 公理加载器，统一加载并调度各 axiom
examples/
  demo_verify.py      — 验证演示脚本
```

## 状态

- 验证状态：8 条公理已定义，PASS/FAIL 逻辑就绪
- 依赖：Python PIL/Pillow, numpy

## 关键文件

| 文件 | 职责 |
|------|------|
| axioms/axiom1_growth.py | 生长法则验证，判断形态是否符合生长约束 |
| axioms/axiom2_light.py | 光影法则验证，检查光影一致性 |
| axioms/axiom3_color.py | 色彩法则验证，评估色彩合理性 |
| axioms/axiom4_boundary.py | 边界法则验证，检测边界完整性 |
| axioms/axiom5_narrative.py | 叙事法则验证，判断叙事连贯性 |
| axioms/axiom6_freedom.py | 自由法则验证，评估创作自由度 |
| axioms/axiom7_causal.py | 因果法则验证，检查因果关系 |
| axioms/axiom8_causal.py | 因果法则扩展验证 |
| core/axiom_loader.py | 加载所有 axiom 模块，提供统一验证入口 |
| examples/demo_verify.py | 演示如何对图像执行公理验证 |

## 用法

```python
from wukong_constraints.core.axiom_loader import load_axioms

axioms = load_axioms()
for name, axiom in axioms.items():
    result = axiom.verify(image)
    # result = {"score": 0~1, "method": "...", "pass": bool, "detail": "..."}
```

## 备注

- 这套公理是 **wukong-eye 验证层**的依据，wukong-eye/core/axiom_verifier.py 调用本模块
- 各 axiom 统一返回 `{"score": 0~1, "method": "...", "pass": bool, "detail": "..."}`
- 与 **wudao-core/axioms/** 的教练公理体系对应：教练公理负责生成约束，裁判公理负责验证结果
