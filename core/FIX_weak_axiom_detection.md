# P0 修复记录 — 2026-04-20
**修改文件：** portrait_constraint_bridge.py + axiom_verifier.py

---

## 修复 1：弱公理检测 ceiling/floor 混淆

**文件：** `wukong-constraints/core/portrait_constraint_bridge.py`
**根因：** DEFAULT_TARGETS 是 portrait 场景 ceiling（growth=0.09, narrative=0.12），弱公理检测 `v < target*0.9` 误将所有非几何公理判为"强"→ weak_axioms=[]

**修复：** 非几何公理用 `score < 0.5`，几何公理在默认 ceiling 时排除

---

## 修复 2：boundary/causality/growth 全局读数错误（P0）

**文件：** `wukong-eye/core/axiom_verifier.py`
**根因：** `AxiomVerifier.__init__` 接受 float32 0~1 输入，但 `verify_boundary` 和 `verify_causality` 内部 `gray.astype(np.uint8)` 将 0~1 float 直接转 uint8 → 全变 0

**影响：**
- `boundary` 对所有 float32 输入永远 = 0.0
- `causality` 的连通域计算同理 → 固定 0.30
- `growth` 的 Sobel 梯度受影响 → 偏低

**修复：**
1. `__init__` 统一将 arr 归一化到 0~255 uint8（1 行改动）
2. `verify_boundary` 内部增加 `gray.max() <= 1.0` 保护

**修复前后对比（4 张真实图）：**

| Axiom | dragon(修前) | dragon(修后) | human(修前) | human(修后) |
|-------|-------------|-------------|------------|------------|
| boundary | **0.0000** | **0.4400** | **0.0000** | **1.0000** |
| causality | **0.3001** | **0.6371** | **0.3000** | **0.6038** |
| growth | 0.0863 | 0.3216 | 0.0405 | 0.1666 |
| light | 0.5004 | 0.5965 | 0.5002 | 0.5414 |

**弱公理检测结果（修后）：**
- dragon: `['boundary', 'color', 'freedom', 'layout']`
- human: `['color', 'freedom', 'layout']` ← boundary=1.0 不再弱 ✅
- cat: `['boundary', 'color', 'freedom', 'layout']`
- tree: `['color', 'freedom', 'layout']` ← boundary=1.0 不再弱 ✅

---

## 遗留问题

1. **constraint_solver rules.apply() 返回默认值** — 对所有输入返回相同硬编码参数，与 axiom_scores 无关。P1。
2. **portrait_constraint_bridge.py line 50 语法 bug** — `_sys.path.remove(item, idx)` Python 3 不支持。P1。
