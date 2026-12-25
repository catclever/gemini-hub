---
title: Zoetrope 基于截面体积守恒与环向张力的实时弹力压肉微凹规范 (#067)
description: '#067 Real-time volumetric hoop-tension & volume-conserving skin indentation:
  CharacterSoftTissueProfile (no double-mult), 3-tier PART_ELASTIC_INDENT_BANDS cascade,
  body_base.glb cross-section sampler (80 vertical + 32 forearm bins), pre-DQS Pass
  0 deformation with 0.85x garment cuff seating, analytic normals & crevice AO, 0
  extra samplers, 0 GC.'
date: '2026-12-25'
---

# Zoetrope 基于截面体积守恒与环向张力的实时弹力压肉微凹规范 (#067)

> **适用模块**：`mannequins/body_presets.json`、`parts/part_spec.py`、`garments/export_live_assets.py`、`assets/live_parts/live_parts_index.json`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`Tests/test_volumetric_skin_compression_067.py`。
> **前置规范**：`#066`（四档 `GarmentFitProfile` 与 GPU 锥形胶囊外推）。

## 1. 双维度解耦数据模型（去双乘 + 三层覆写）

- **角色软组织档案（`soft_tissue` in `mannequins/body_presets.json` → `live_parts_index.json`）**：
  - 不使用全局软度双乘；每个分区直接写最终软度（`default` 仅作未列分区兜底），外加体积守恒外溢比 `bulge_ratio`。
  - `xiaoan_full`: `default=1.0, bulge_ratio=0.42`, zones: `thigh=1.15, calf=0.85, waist_hip=1.05, bust=1.0, arm=0.90, neck_ankle=0.25`.
  - `kaelina_curvy`: `default=0.55, bulge_ratio=0.26`, zones: `thigh=0.55, calf=0.45, waist_hip=0.45, bust=0.70, arm=0.45, neck_ankle=0.20`.
- **服装弹力束口三层继承覆写（`parts/part_spec.py` → `live_parts_index.json`，镜像于 `web/live_cloth_xpbd.js`）**：
  1. Tier 1：`LAYER_DEFAULT_ELASTIC_BANDS`（新衣/AI 看图生衣兜底）。
  2. Tier 2：`PART_ELASTIC_INDENT_BANDS`（单品独立覆写 `rest_circ_m` $C_0$、`stiffness_mm` $k$、`half_width_m` $w$、`zone`、`limb`、`y_norm`、`bulge_dir`、`cuff_seat_ratio` 及形态键滑落/脱下追踪；11 件宽松/挺括衣物显式 `()`）。
  3. Tier 3：`resolve_garment_elastic_bands(..., variant_id=...)` 预留 `variant_tension_mult`（默认 `1.0`）。
- **纯 Python 索引同步**：`garments/export_live_assets.py` 的 `sync_skin_compression_in_live_parts_index` 无需 `bpy`，且严格保留 `anime_head_3d`、`anime_head_scale: 1.09`、`fit_profile`、`sockets_3d` 与 `accessory_rig`。

## 2. 运行时截面体积采样与环向张力求解（`web/live_cloth_xpbd.js`，零 DOM/WebGL / 零每帧 GC）

- **`buildBodyCrossSectionProfile(rigData)`**（`WeakMap` 缓存，~3.7 ms）：严格按 4 骨区域权重过滤 `body_base.glb` 顶点，构建躯干/左右腿 80 层高度截面与左右前臂 32 层斜轴截面，结合解剖骨芯占比得出可压缩软肉厚度 `h_soft`。
- **`solveActiveSkinIndentBands(...)`**：
  - 环向应变：$\varepsilon = \max(0, (C_{\text{body}}(y_{\text{cuff}}) - C_0) / C_0)$（当滑落到 $C_{\text{body}} \le C_0$ 时压凹与鼓肉自动物理归零 `0.000 mm`）。
  - 压凹深度：`indentM = min(stiffnessM * eps * zoneSoftness * tensionScale, h_soft * 0.14, 0.0035)`；局部体积守恒鼓肉安全上限 `<= 0.0014 m`；多带同区重叠软饱和合并（`<= 3.5 mm`）。
  - 预分配复用缓冲（`MAX_SKIN_INDENT_BANDS = 6`），支持左右腿独立通道（`state_slouch_one` 仅下移右腿 `-X`），并输出触发单品各自的 `cuff_seat_ratio`（`0.85`）子集映射。

## 3. Pass 0 着色器实现与 QA 开关（`web/live_gbuffer.js` + `web/live_stage_controller.js`）

- 严格在刚性 52 骨 DQS 蒙皮（`dqTransformPoint`）之前执行 rest-space 变形（**0 新增纹理采样器**，Pass 0 保持 1 `sampler2D`）：
  - `uvec4 u_skinJointRegionBits[2]` 64 骨 4-bit 区域掩码（跨区域 `0.000 mm` 渗漏）；
  - `mode == 1`（素体）：高斯压凹 + 凹槽外缘体积守恒微鼓 + 解析导数 `dr/ds` 法线偏转 + 轻微接触凹槽 AO（`v_skinIndentAo ∈ [0.89, 1.0]`）；
  - `mode == 2`（触发衣物束口）：仅对自身活跃束口同步向内收紧 `0.85×` 入槽（零悬空空气缝）；
  - 主渲染与 `pickLayerAtStageUv` 1:1 对齐。
- 冻结 `web/player.js` 未改动；运行期调试接口挂于 `window.ZoetropeSkinCompression.{setEnabled, isEnabled, setScale, getScale, getStats}`。

## 4. 实测基准（站姿过膝袜 $C_0 = 0.325\text{ m}$）
- `xiaoan_full`（$C=0.460\text{ m}$）：压凹 `2.62 mm` / 上缘鼓肉 `1.08 mm` / 袜口入槽 `2.23 mm`；`slouch_one` 后右腿（$C=0.311\text{ m}$）归零 `0.00 mm`。
- `kaelina_curvy`（$C=0.431\text{ m}$）：压凹 `0.99 mm` / 上缘鼓肉 `0.26 mm` / 袜口入槽 `0.84 mm`；`slouch_one` 后右腿（$C=0.310\text{ m}$）归零 `0.00 mm`。
