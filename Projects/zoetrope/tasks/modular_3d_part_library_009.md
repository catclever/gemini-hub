---
id: modular_3d_part_library_009
title: Stage 2：构建标准挂点模块化 3D 发型与服饰部件库
status: backlog
priority: high
tags:
- roadmap
- stage-2
- parts
- wardrobe
session: null
---

# Stage 2：构建标准挂点模块化 3D 发型与服饰部件库

## 任务目标与背景
路线图 Stage 2（模块化部件模型库）：基于 Stage 1 标准骨骼挂点，建立可自由混搭的 3D 发型、服饰与配饰部件库。

### 核心目标与交付
1. **标准槽位与挂点契约**：定义 `hair_slot`、`headwear_slot`、`top_slot`、`bottom_slot`、`outerwear_slot`、`prop_slot` 的挂载变换、非重叠 UV 裁片区与布料物理顶点组（`Pin Group`）。
2. **首批基础廓形部件资产**：
   - 发型：长直发、双马尾、短发波波头（带发尾弹簧骨权重）；
   - 服饰：贴身上衣、蓬蓬袖上衣、A 字裙、百褶长裙、短裤/长裤、披风（带 `CLOTH` 物理参数模板）。
3. **防皮肤穿模机制**：为每件覆盖躯干/四肢的服饰部件附带 `body_occlusion_mask`（规范空间遮挡掩码），组合换装时自动隐藏被覆盖的素体皮肤面片。
4. **验收标准**：任意基模体型 + 任意「发型 × 上衣 × 下装」组合在 Blender 批量自动拼装零报错、UV 岛零重叠、基础摆动测试无穿模。

前置依赖：`base_body_parametric_mannequins`。起源对话：`conversation://dcaf8740-0d87-4a14-a6a7-a41d87b40c30`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
