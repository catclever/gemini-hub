---
title: Zoetrope 挂脖装 3D 参数化双模板与后颈解扣自由末端 1D XPBD 垂落物理规范 (#106)
description: '#106 Parametric dual halterneck 3D templates (top_halter + underwear_halter_bralette,
  PART_CATALOG 29->31) and back-neck unclasp free-end 1D XPBD drape physics spec:
  twin independent ribbon topology with 1.2mm nape clasp seam, chin-filtered neck_column
  tapered capsule, Euler-Elastica exact-arc-length 20-65% neck-side glide (zero accordion
  zigzag) & 65-100% pure-gravity front-chest drape (<0.09ms/strap), #051 template
  registration, 2-layer halter stacking, and dual-character Chrome WebGL2 QA.'
date: '2026-12-31'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope 挂脖装 3D 参数化双模板与后颈解扣自由末端 1D XPBD 垂落物理规范 (#106)

> **适用模块**：`parts/part_spec.py`、`parts/build_parts.py`、`garments/state_engine.py`、`garments/character_registry.py`、`garments/character_profiles.py`、`contracts/build_cel_wardrobe_sheets.py`、`pipeline/garment_gen.py`、`web/live_cloth_xpbd.js`、`web/wardrobe_state.js`、`web/wardrobe_stack_engine.js`、`web/asset_registry.js`、`Tests/test_halterneck_garment_1d_xpbd_106.py`。
> **前置底座**：直接建立在 `#080` 1D 悬链 XPBD 与 Split-Draw（`bodiceStaticVao` + `strapXpbdVao`）之上；零新增前端 UI、零新增采样器/属性、严格维持 `web/live_cloth_xpbd.js` 纯 ES DAG (`["./math3d.js"]`) 与 `web/asset_registry.js` 零 import 叶子约束。

## 1. 挂脖装参数化双模板（`PART_CATALOG` 29 → 31）
1. **共享参数化挂脖带生成器（`parts/build_parts.py:_add_halter_neck_straps`）**：
   - 生成**左右两条拓扑独立的开放 4 边扁带**，前端紧贴前胸/罩杯上缘（`< 6 mm` 间隙），沿上胸锁骨汇向颈侧并贴合实时 `ctx.neck_mask` 极坐标截面绕至后颈（`z_nape_norm ≈ 0.854–0.856`，位于颈环下方与斜方肌上方），在后颈正中留 `±1.2 mm` 极微搭扣缝——静息态视觉连续一体，解扣时无需运行期撕裂拓扑即可直接作为两条独立自由末端链求解。
   - 双模板均纳入 `SLEEVELESS_TORSO_PARTS`，天然允许 `mixamorig:Neck` + `Spine2` + `Shoulder` 权重（`0` 臂骨串扰），静息态随歪头/转颈自然跟随。
2. **双模板规格与叠穿间隙**：
   - **`top_halter`（挂脖露背短上衣）**：`wardrobe_layer="top"`、`fitted_knit`、`woven_fabric`、甜心领前襟 (`0.766`) → 低露背 (`0.698`)、带宽 `14 mm` / 净空 `5.2 mm`、支持 `state_half_off`（前襟上缘下褪）与 `state_hem_lift_1..5` / `state_back_hem_lift_1..5`；
   - **`underwear_halter_bralette`（挂脖蕾丝文胸）**：`wardrobe_layer="underwear_top"`、`second_skin_elastic`、`_BRALETTE_UNDERBUST` 压肉带、`knit_sheer`、带宽 `8 mm` / 净空 `3.6 mm`（静息态即自然内嵌于 `top_halter` 内部），支持 `state_half_off` 罩杯松落；
   - 两者均已注册至 `SLOT_PART_CATALOG` / `SLOT_TEMPLATE_PART_OPTIONS`，支持 `#051` AI 生衣原生按真挂脖 UV 模板生成。

## 2. 颈部贴肤胶囊与后颈解扣自由末端 1D XPBD（`web/live_cloth_xpbd.js`）
- **统一路由**：导出 `isHalterGarmentPart(partId)` 并并入 `isStrappedGarmentPart(partId)`，零改动自动复用 `live_gbuffer.js` Split-Draw 与 `live_stage_controller.js` `instanceId` 生命周期回收。
- **贴肤颈部胶囊 `neck_column`**：在 `buildStrapShoulderArcColliders` 中按 `mixamorig:Neck` 顶点（过滤下巴前突 `z_glb > neckCenterZ + 0.052*scaleH`）动态拟合锥形胶囊（`xiaoan_full 47.6→45.7 mm`、`kaelina_curvy 45.5→38.2 mm`），`STRAP_MAX_COLLIDERS` 扩至 `16`。
- **三段连续后颈解扣物理（复用既有 `half_off` `[0..1]` 滑块）**：
  - `0%–20%`（后颈微松）：后颈搭扣微开并沿颈根放松；
  - `20%–65%`（绕颈侧前滑）：释放 `p[N-1]` 为自由末端（`invMass = 1.0`），以 **Euler-Elastica 等弧长切向积分引导**（严格按 `restSegLen[i]` 步进零轴向压缩，彻底根除短贝塞尔引发的 `45%` 手风琴折线）+ 上胸包络护栏（含 `underwear_halter_bralette` 专属 `innerChestFloorM = 4 mm` 净空底线与 `iClavRest = 0.62*(N-1)` 覆盖锁骨段）引导丝带贴合 `neck_column` 滑过锁骨；
  - `65%–100%`（胸前自由垂荡）：引导刚度归零，纯世界重力驱动整条自由丝带垂落胸前，`hintEndN = null` 配合 `#080` Round-3 Rodrigues 帧间平行传输 + 无绕回 holonomy 稳定器实现零扭转闪白，静止收敛 `#069` 自动休眠（`rms = 0.0`），活跃单带 `0.081–0.086 ms`。
- **双层挂脖叠穿**：`underwear_halter_bralette`（`tierOffset = 0.0 mm`）< `top_halter`（`tierOffset = 3.6 mm` + `stackClearanceExtraM`），严格外压内零穿插。

## 3. 验收基线
- 专项实模单测 `Tests/test_halterneck_garment_1d_xpbd_106.py`（双角色 4 个真实 GLB）：**5/5 OK (`2.599s`)**，`colPenMm = 0.000 mm`、`minCos >= 0.844`、`minNormDot >= 0.848`、`0.081–0.086 ms/strap`；
- 既有回归：`#080` (8/8 OK)、`#025` (6/6 OK)；
- Chrome WebGL2 双角色视觉拼图（`H1_xiaoan`、`H1_kaelina`、`H2` 含双层挂脖叠穿）：`console_errors = 0`、`failed_requests = 0`，主代理逐张目视审查通过。
