---
title: Zoetrope 细肩带实时 1D 悬链 XPBD 绕肩滑落与挂臂悬垂物理规范 (#080)
description: '#080 Real-time 1D catenary XPBD shoulder-strap slip & arm-hanging physics
  spec: pure-geometry 28-particle uniform arc-length strap extraction across all 4
  strapped templates & #051 custom variants, skin-tight shoulder-arc & upper-arm colliders,
  3-regime 0-100% deltoid roll & gravity U-drape with #069 buckling/sleep (<0.07ms/strap),
  Split-Draw bodiceStaticVao + strapXpbdVao zero-regression integration, instanceId
  3-layer stacking, and Chrome WebGL2 dual-character QA.'
date: '2026-12-30'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope 细肩带实时 1D 悬链 XPBD 绕肩滑落与挂臂悬垂物理规范 (#080)

> **适用模块**：`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`。
> **零新增前端 UI / 严守既有契约**：Pass 1 维持 `8` 采样器、`staticVao` 维持 `15` 属性、`web/live_cloth_xpbd.js` 严格纯 ES 模块（唯一静态 import `["./math3d.js"]`、零 DOM/WebGL/顶层 `await`）、`isXpbdHangingClothPart` 契约与 Class B `instanceCount` 守恒。

## 1. 统一纳管范围与纯几何自动拓扑提取
- **显式肩带注册门控（`isStrappedGarmentPart(partId)`）**：
  - 统一纳管 `underwear_bralette`、`inner_top_camisole`、`top_fitted`、`dress_camisole_mini` 及所有继承这些模板 `partId` 的 `#051` AI 生衣变体（如 `custom_underwear_top_7d711193` 紫色蕾丝文胸、`custom_top_e8763d10`）；
  - **显式排除** `top_puff_sleeve`、`top_sailor_blouse`、`outerwear_cardigan`（它们虽然也有 `W=296` 的肩缝/育克条连通分量，但不属于细肩带吊带装）。
- **纯几何自动提取（`extractStrapChainsFromMesh`）**：
  - 27 邻域空间哈希焊缝（`eps = 1e-5 m`）+ 连通分量识别左右细肩带（实测双角色 8 个 GLB 均为 `37 环 × 8 截面点` 开放管带，弧长 `370–469 mm`，宽 `6–24 mm`）；
  - 多源测地 Dijkstra 弧长参数化 + **80 采样均匀弧长重采样**至 `N = 28` 中心线粒子（相邻段长比 `< 1.02`，彻底消除非均匀采样导致的 `0.1 mm`/`54 mm` 退化边）；
  - 预计算无扭转 **Bishop（平行传输）正交标架** `(T0, N0, B0)` 与逐顶点局部截面偏置 `(segIdx, segAlpha, offsetT, offsetN, offsetB)`，静止态还原误差 `< 0.1 mm`、保宽零压扁零拧麻花；
  - 首尾锚点绑定至衣身主分量最近 `K = 4` 个非肩带顶点，实时跟随衣身 DQS + `#034`/`#064` 半褪下落（`0.000 mm` 脱钩误差）。

## 2. 贴肤肩弧碰撞体、三段连续滑落与 `#069` 防闪动休眠
- **贴肤肩弧 + 上臂碰撞体（`buildStrapShoulderArcColliders` / `evaluateStrapWorldColliders`）**：
  - 按 `body_base.glb` 真实素体顶点分位数一次性拟合（WeakMap 按 `rigModel` 缓存）：`left/right_clavicle_bridge`（`36–41 mm`）、`left/right_deltoid_cap`（`wArm >= 0.45` `p68` 拟合 `46–48 mm`）、`upper_torso_ribcage`，并为细肩带单独拟合贴肤上臂胶囊（`p72`，`xiaoan_full 47.6→41.8 mm` / `kaelina_curvy 43.5→37.4 mm`，仅在肩带碰撞器内覆盖 `worldEllipsoids14` 中用于披风的宽包络上臂胶囊，不改动 `worldEllipsoids14` 既有行为），再拼接 `pelvis_hips`、`waist_belly`、`chest_bust_l/r`、`left/right_forearm`。
  - **多层叠穿径向分层**：`totalClearanceM = 1.2 mm + strapHalfThick + tierOffset (underwear_top: 0 / inner_top: 1.8 / top|dress: 3.6 mm) + stackClearanceExtraM`，保证「文胸 < 吊带 < 连衣裙」外层肩带自然压在内层外侧零穿插。
- **三段连续物理驱动（复用现有左/右/双肩 `undressDir` 与 `half_off` `[0..1]` 滑块）**：
  - `0%–25%`（贴肩微松）：轻微外滑向肩峰，零穿锁骨；
  - `25%–70%`（绕三角肌滑落）：紧贴三角肌表面的双段二次 Bezier 切向摩擦引导（顶点置于 `0.94 * rDelt` 内侧由碰撞投影紧贴皮肤，严禁向外悬空），`slip >= 0.72` 引导刚度归零；大幅跳变（`|Δslip| > 0.06`）触发渐进扫掠 + `48` 步纯重力沉降，杜绝直线切肩；
  - `70%–100%`（挂臂 U 形垂荡）：纯世界重力（复用 `#064` `worldGravityDir`）+ 紧抗拉柔顺度（`4e-8 / 2e-8`）+ 极软抗弯（`2.5e-2 / 1.5e-2`）+ 物理逐子步阻尼（`Math.pow(0.84, subDt * 60) ≈ 0.957`），自然垂落为贴近上臂外侧的垂直 U 形软环，抬手/摆臂实时被上臂胶囊承托或自然滑落腋侧，彻底消除旧 `Spine2/Shoulder` 权重拉扯。
- **防闪动与休眠（复用 `#069` & 严守公墓坑 #4）**：
  - 受压边无量纲屈曲柔顺度（`4.5 * wSum` / `12.0 * wSum`）+ `22%` Rayleigh 约束速度阻尼 + 最终碰撞投影严格排在所有约束/引导之后（含边中点/四分点防穿隧守卫与 `0.80/0.92` `prevPos` 同步）；静止收敛 `rms < 2 mm/s` 自动休眠（`0.00 ms`），活跃单带步耗 `0.049–0.065 ms < 0.1 ms`。

## 3. 「目标层 × 修正层」解耦渲染接入（零回归 Split-Draw）
- **`dress_camisole_mini`（Class B `xpbdVao`）**：在 `LiveXpbdClothInstance` 内嵌 `this.strapSolver`，于裙摆嵌入写入 `outPositions` 后、`_recomputeRenderNormals()` 前就地覆写肩带顶点（零额外 Draw Call，豁免旧 `_fold_strap_compact` 硬拽）。
- **`underwear_bralette` / `inner_top_camisole` / `top_fitted` 及 `#051` 变体（Class A `staticVao`）**：
  - `slipL == 0 && slipR == 0` 时完全走原 `gp.vao`（`0.000 mm` 回归，100% 保护 `#066/#067/#089/#094`）；
  - `slip > 0` 时启用不可变 `gp.bodiceStaticVao`（衣身保留全套 GPU `#067` 压肉、`#089` 软体抖动、`#094` 原码拟合、`#066` 外推）+ 紧凑 `gp.strapXpbdVao`（仅上传 `~600` 肩带顶点，按 `instanceId` 隔离于 `LiveXpbdClothManager.strapInstances` 并由 `_lastStrapUploadKey` 支持叠穿与 `pickLayerAtStageUv` 拾取）。
  - `web/live_stage_controller.js` `_pruneStaleLiveXpbdInstances` 同步保留/回收活跃肩带实例。

## 4. 验收基线
- 专项单测 `Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**7/7 OK (7.030s)**（双角色 8 个真实 GLB，穿透 `0.000 mm`，单带 `0.049–0.065 ms`）；回归 `#069` (2/2)、`#064` (7/7)、`#086` (6/6) 全绿。
- Chrome WebGL2 视觉实测：双角色肩带拼图（含 `#051` 紫色蕾丝文胸 `custom_underwear_top_7d711193`、背面、抬手 `wave_hello`、左单肩与三层叠穿）+ `visual_regression_harness.py --sheets D` 均 `console_errors = 0`、`failed_requests = 0` 且目视审查通过。
