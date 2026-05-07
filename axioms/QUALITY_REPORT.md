# wukong-constraints 公理质量抽检报告

## 检查范围

`wukong/wukong-constraints/axioms/` 下 axiom1~4

## 总评：原型级，非生产级

四个公理都是独立的验证脚本，设计目标是"证明概念可行"而非"集成到 pipeline 中复用"。正确性无问题，但工程成熟度有差距。

---

## axiom1_growth — 生长轴偏差检测

**算法**：PCA → 主轴方向 → 与竖直轴夹角
**正确性**：✅ 数学正确，PCA 主成分分析找锥体主轴是标准方法
**工程评级**：B-

**问题**：
- 输出只有角度值，没有 score (0~1)，与 AxiomVerifier 接口不兼容
- `generate_cone_points()` 是 demo 用法，不应在公理验证代码中
- 缺少输入接口——没有接收外部图像的能力

**生产化建议**：拆分为 `compute_growth_axis(points)` 可复用函数，加 `score = 1 - angle/180` 归一化

---

## axiom2_light — 光影约束

**算法**：PIL 逐像素球面渲染 + Lambert 漫反射
**正确性**：✅ 物理正确（ambient + diffuse，法向量归一化）
**工程评级**：C+

**问题**：
- **性能定时炸弹**：300×300 球体 = ~28000 次 draw.point()，扩展到 400×400 或 video 帧率时极慢
- 硬编码输出路径 `C:/Users/Public/sphere_left.png`
- 无 score 输出，只有 print PASS/FAIL
- 光源方向写死在 main() 里

**生产化建议**：用 NumPy 矢量化替代 PIL 逐像素（wukong-painter 已有 Light/FiveTones 实现），或直接走 GPU（wukong-chip 已验证）

---

## axiom3_color — 色彩情绪检测

**算法**：缩放至 50×50 → 提取主色相 HSV → 情绪分类
**正确性**：✅ 简单但正确
**工程评级**：B

**问题**：
- 缩放至 50×50 丢失细节（2500 像素采样），对渐变图不敏感
- 情绪分类只有 4 个桶（passion/warm_energy/calm/cool），粒度粗
- 无 score 输出

**生产化建议**：增加采样密度（200×200），情绪分类可参考 wukong-eye 的 hsv_triple_v2（已有 H/S/V 三维度 + freedom_level）

---

## axiom4_layout — 布局约束

**算法**：视觉权重（面积+字号）→ 权重比 → 留白占比
**正确性**：✅ 逻辑正确
**工程评级**：C

**问题**：
- `img.getpixel((x,y))` 逐像素扫描 800×600=480000 次，极慢
- 元素数据硬编码在 main() 里，无输入接口
- 留白判断只看纯白，不考虑实际背景色
- 无 score 输出

**生产化建议**：用 NumPy `np.any(img != white, axis=2)` 替代逐像素，输入接口改为接收元素列表 + 图像

---

## 与 AxiomVerifier 的差距

wukong-eye/core/axiom_verifier.py 中实际运行的公理验证是完全不同的实现：

| 公理 | constraints 版本 | eye 版本 | 说明 |
|------|-----------------|---------|------|
| growth | PCA 锥体 | segment_mean_corr | eye 版接收任意图像 |
| light | PIL 逐像素 | segmented_contrast_v2 | eye 版无需渲染，直接分析 |
| color | HSV 4桶分类 | hsv_triple_v2 | eye 版 3 维度更精确 |
| layout | 逐像素留白 | otsu_contour_count | eye 版 Otsu + 相关性 |
| narrative | ❌ 无 | exist_text | eye 版独有 |
| boundary | ❌ 无 | otsu_contour_count | eye 版独有 |
| freedom | ❌ 无 | hsv_triple_v2 (自由度) | eye 版独有 |
| causal | ❌ 无 | visual_causal_proxy | eye 版独有 |

**结论**：constraints/axioms/ 是概念验证代码，eye/core/ 才是生产实现。两者不应混淆。

---

*报告人：代可行 | 2026-04-14*
