---
title: Zoetrope 服装统一贴合分档（GarmentFitProfile）与锥形胶囊 GPU 防发胖规范 (#066)
description: '#066 Unified 4-tier GarmentFitProfile (second_skin_elastic/fitted_knit/tailored_structured/draped_loose),
  skin-conformal legwear_overknee_socks rebuild (~1.56mm mean gap), GPU Pass 0 tapered-capsule
  pushout with morph_only gating (0.0mm standing bloat), and #047 Xiaoan leg calibration
  + 1.09x neck-safe 3D head scale.'
date: '2026-12-25'
---

# Zoetrope 服装统一贴合分档（GarmentFitProfile）与锥形胶囊 GPU 防发胖规范 (#066)

> **适用模块**：`parts/part_spec.py`、`parts/build_parts.py`、`garments/state_engine.py`、`garments/export_live_assets.py`、`assets/live_parts/live_parts_index.json`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`Tests/test_garment_fit_and_tapered_capsule_066.py`。
> **前置归档关联**：`#047`（`xiaoan_full` 收腿校准 + `anime_head_scale: 1.09` 颈部无缝 rest-space 缩放）。

## 1. 四档贴合分档单一事实源（`GARMENT_FIT_PROFILES`）

| 档位 | 覆盖部件/层级 | 建模目标间隙 / 基底 / 后细分 | GPU 外推模式 (`gpu_pushout_mode`) | 外推缩放 (`gpu_pushout_scale`) |
| --- | --- | --- | --- | --- |
| `second_skin_elastic` | `legwear`, `underwear_bottom`, `underwear_top`, `gloves_wrist` | `1.6 mm` / `1.5 mm` / `1.0 mm` | `morph_only`（穿戴态 `morphActivity == 0` 精确 `0.000 mm` 外推；滑落/半褪经 `smoothstep(0.01, 0.15, u_morphActivity)` 平滑介入） | `1.0` |
| `fitted_knit` | `inner_top`, `top_fitted`, `neckwear` | 既有余量 | `tapered_capsule` | `0.5` |
| `tailored_structured` | `bottom_shorts`, `bottom_trousers`, `bottom_skirt_pencil`, `top_sailor_blouse`, `footwear` | 既有余量 | `tapered_capsule` | `0.75` |
| `draped_loose` | `top_puff_sleeve`, `bottom_skirt_a_line`, `bottom_skirt_pleated_long`, `dress_camisole_mini`, `outerwear_cardigan`, `outerwear_cloak` | 既有余量 | `tapered_capsule` | `1.0` |

- `parts/part_spec.py` 的 `get_garment_fit_profile(layer_id, part_id)` 与 `web/live_cloth_xpbd.js` 的 `resolveGarmentFitProfile` 保持 1:1 契约一致。
- `garments/export_live_assets.py` 通过 `sync_fit_profiles_in_live_parts_index` 将 `fit_profile`、`gpu_pushout_mode`、`gpu_pushout_scale` 写入双角色全部 19/19 服装部件元数据，同时严格保留 `anime_head_3d` 与 `xiaoan_full` 的 `anime_head_scale: 1.09` / `anime_head_scale_pivot`。
- `garments/state_engine.py` 保留旧版 `get_basis_clearance_for_layer`（兼容 `#030` 单测），并新增 `get_fit_profile_basis_clearance_for_part` / `get_fit_profile_basis_pushout_margin_for_part`（`legwear`: `1.5 mm` / `0.25 mm` margin）。

## 2. `legwear_overknee_socks` 贴肤薄壳重建

- 废除原先 `extract_polar_ring(±18mm max)` + 硬编码 `+3.6/+4.8 mm` 膨胀方案，改为基于实时 `hm08` 素体多边形克隆的统一腿+脚贴肤薄壳（`1.6 mm` 目标 + `+0.35 mm` Catmull-Clark SUBSURF L1 微缩补偿 + `+0.45 mm` 精致袜口边缘 + 趾间凹陷保护），完整保留 `z_top=0.402` 蕾丝袜口 UV 映射与 5 项滑落形态键。
- 实测双角色静态贴肤均值：`xiaoan_full` `~5.7 mm -> 1.57 mm`、`kaelina_curvy` `~5.9 mm -> 1.56 mm`。

## 3. GPU Pass 0 真实锥形胶囊外推（零新增采样器 / 零每帧 GC）

- `web/live_cloth_xpbd.js`：清除大腿/小腿硬编码大半径保底（`thighR=0.046*scaleH`, `shinR=0.028*scaleH`），拟合专用 GPU 锥形胶囊核（大腿 `gpuTMin=0.18` 剔除臀部干扰、`p25` 内切半径，独立于 CPU XPBD `#037`/`#065` 碰撞体，确保坐姿/劈叉裙摆不穿模），并提供零 GC `packGarmentColliderUniforms`。
- `web/live_gbuffer.js`：Pass 0 与 `pickLayerAtStageUv` 同步升级为 `u_bodyCapsuleA[14]`、`u_bodyCapsuleB[14]`、`u_gpuPushoutParams` 与 `evalBodyColliderPushW`。
- 实测站姿 GPU 胖推：双角色 `legwear_overknee_socks`（`40.7/36.7 mm -> 0.0 mm`）、`underwear_brief`（`62.7/85.3 mm -> 0.0 mm`）、`gloves_fingerless`（`23.5/25.8 mm -> 0.0 mm`）归零；`bottom_shorts`/`bottom_trousers` 被推顶点下降 `92%–100%`。

## 4. 延后待讨论：模块 3（实时束口压肉微凹）
- 暂未实装。待后续按**不同角色体型软肉差异**与**不同服装/材质束口压力差异**单独设计（推荐沿用 `#047` 的 DQS 前 rest-space 顶点微变形模式，零新增采样器、零重烘焙）。

## 5. `#047` 同步归档参数记录（`xiaoan_full`）
- 腿围校准：移除 3 项大腿增粗项，放宽 `torso/measure-hips-circ-decr`（`0.56 -> 0.42`，臀围 `97.46 cm`），新增 12 项对称收腿项（小腿围 `34.15 -> 30.16 cm`、大腿 `zn=0.44` `58.07 -> 53.70 cm` / `zn=0.40` `55.50 -> 46.76 cm`）。
- 3D 头模比例：在 `assets/live_parts/live_parts_index.json` 的 `xiaoan_full.parts.anime_head_3d` 设置 `anime_head_scale: 1.09`、`anime_head_scale_pivot: [0.0, 1.4, 0.028]`，`web/live_gbuffer.js` 在 DQS 蒙皮前执行颈部焊接 `0.000 mm` 锁定与头饰联动缩放（`neckwear` 排除）。
