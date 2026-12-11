---
title: Zoetrope × Xiaoan 服装版型、操作轴与覆盖映射规范 (V1.0)
description: Formal V1.0 taxonomy of 9 garment archetypes, 8 physical state axes,
  star-tree mutual exclusion + curated allowed_combos whitelist, single-Shape-Key
  graded sampling, and bidirectional xiaoan-tamagotchi body_topology bridge (#021).
date: '2026-12-11'
---

# Zoetrope × Xiaoan 服装版型、操作轴与覆盖映射规范 (V1.0)

完整设计文档见：`~/.gemini/Projects/zoetrope/design/2026-12-11_garment_affordance_and_taxonomy_spec.md`（关联 `#021`）。

## 1. 核心架构原则
- **版型能力驱动（Affordance-Driven）**：状态档位绑定在单品物理版型（`archetype`）与动作轴（`state_axes`），而非槽位硬编码；前端依据 `layered_reel.json` 中的 `state_axes` 动态渲染控件。
- **星型互斥主轴 + 少量白名单组合（`allowed_combos`）**：物理互斥轴（如短裙的 `hem_lift` 与 `waist_slide`）围绕 `worn` 形成星型互斥树（加法收敛，不跑笛卡尔积）；仅对高表现力双轴组合（如开衫 `slightly_open+right_shoulder`、`wide_open+arm_crook`、短裙 `waist_tilted+hem_lift_1`）显式声明 `allowed_combos`，通过 Blender Shape Key 线性叠加增量烘焙，单件总状态稳控在 6~10 个以内。
- **单 Shape Key 多级程度采样**：连续形变（如 `hem_lift`、`strapless_drop`）只需 1 个满幅度 Shape Key，按 `graded_samples`（如 `[0.35, 0.65, 1.0]`）自动烘焙多档渐变。

## 2. 九大服装物理版型 + 配饰类
1. `front_open_top`（前开襟上装/外套：衬衫、开衫、夹克）→ `front_opening` + `shoulder_slip` + `soft_compress`
2. `clasp_cloak`（领扣披风/斗篷）→ `clasp_drape`
3. `pullover_top`（套头上装/泡泡袖）→ `hem_lift (35/65/100%)` ∥ `shoulder_slip` + `soft_compress`
4. `strapless_band`（无肩带抹胸）→ `strapless_drop`
5. `strapped_lingerie`（有肩带内衣/吊带）→ `shoulder_slip (左/右/双)` ∥ `front_unclasp_drop`
6. `one_piece`（连衣裙/连体衣/死库水/睡裙，占 `top+bottom` 双壳）→ `hem_lift` ∥ `shoulder_slip` ∥ `upper_peel_waist`
7. `separates_bottom`（半身裙/短裤/长裤）→ 裙装 `hem_lift` ∥ `waist_slide`；裤装 `waist_unbutton` → `waist_slide`
8. `underwear_bottom`（底裤/安全裤/丁字裤）→ `waist_slide`（含侧系带松开/单侧下滑）
9. `paired_limb`（成对袜/手套/鞋）→ `paired_side (仅左/仅右/双侧)` × `tube_slide`
10. `accessory_unit`（发饰、狐耳、帽、眼镜、项圈、狐尾）→ `soft_compress` / `tilt_shift`

## 3. 与 `xiaoan-tamagotchi` 双向桥接契约
- 对齐 `xiaoan-tamagotchi` 的 18 种 `#类型-`、`global_excludes` 与 `shared/body_topology.json` 三级部位网格。
- 每个 Zoetrope 细粒度状态声明 `xiaoan_status`（归并到 `worn / half_off / removed / misused`）与 `exposed_grids`（该状态额外暴露的 `body_topology.json` 部位节点），便于未来直接驱动 `xiaoan` 覆盖率与物理感官结算。
