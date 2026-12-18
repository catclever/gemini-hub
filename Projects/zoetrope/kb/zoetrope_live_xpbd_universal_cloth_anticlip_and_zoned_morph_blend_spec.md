---
title: Zoetrope Live 2.0 全动作通用防穿模、60Hz 实时 XPBD 悬垂布料与方案 B×C 协同规范 (#037)
description: '#037 Live 2.0 pose-agnostic anti-clipping (body_base.glb auto-fitted
  14 tapered capsules, seat plane, skirt-surface-aware hand IK), 60Hz real-time XPBD
  hanging cloth solver (skirts/dresses/cloaks), and Plan B x Plan C zoned morph coexistence
  & smart mutual exclusion.'
date: '2026-12-18'
---

# Zoetrope Live 2.0 全动作通用防穿模、60Hz 实时 XPBD 悬垂布料与方案 B×C 协同规范 (#037)

## 1. 背景与核心目标
针对 `#034` 结项后实测暴露的两大架构问题：
1. 离线烘焙形态仅保证 `idle_breathe` 站姿 0 穿模，切换至 `sit_idle` 坐姿或自由凹造型后，双手会直接捅穿裙面、大腿前侧与过膝袜穿出裙摆、上臂肩头蹭穿披风前缘；
2. 连续滑块同时拉动「下褪」与「撩起」时，线性 Morph 向量相互抵消拉扯导致布料拧曲。

`#037` 构建独立纯 ES 物理与混合核心 [`web/live_cloth_xpbd.js`](file:///Users/kael/Projects/zoetrope/web/live_cloth_xpbd.js) 并无侵入接入 Live 2.0 渲染器（严格零触碰 `#033/#035/#036` 3D/2D 头部模块），实现 **方案 B（分区权重叠加 + 智能互斥）** 与 **方案 C（60Hz 实时 XPBD 悬垂布料）** 的长期共存协同。

## 2. 方案 B：分区权重混合与智能互斥
- **`classifyGarmentPlanBPolicy(partId, morphTargetNames)`**：
  - `one_piece`（连衣裙，如 `dress_camisole_mini`）：`zoned_coexist` 模式——上半身脱肩/滑落（`y_rest_norm` 经 `[0.53, 0.61]` 平滑开启）与下半身前/后撩裙摆（经 `[0.55, 0.63]` 平滑关闭）按腰线空间分区独立共存，两条滑块可自由同时调节；
  - `pullover_top`（上衣）：`light_shoulder_zoned` 模式——在 `undress_dir` 为 `left`/`right` 单肩且 `half_off <= 0.35`（`LIVE_PLAN_B_LIGHT_SHOULDER_MAX`）时允许与下摆撩起按 `[0.66, 0.74]` 分区共存；超过 `0.35` 或切至 `center`（双肩）时自动平滑清空互斥轴；
  - `separates_bottom` / `strapless_band` / `front_open_top` / `accessory_unit`：`strict_exclusive` 模式——严格执行 `exclusive_axis_groups`，拖动一方自动清空另一方并同步 Live 面板与右侧换装卡片。
- **零额外顶点属性 GPU 分区门控**：复用 `a_color0.a`（`y_rest_norm`）与 `u_morphSlotZones[4]`，仅在上下两轴同时激活时启用分区门控，单轴操作与 `#034` 完全恒等。

## 3. 全姿态常驻 14 居中锥形胶囊 SDF + 裙面感知手部防穿模 IK
- **从真实 `body_base.glb` 自动拟合居中锥形胶囊（`fitTaperedCapsuleFromRigMesh`）**：
  - 首次加载角色时单遍 `O(V)`（~3ms，`WeakMap` 缓存）按骨骼蒙皮权重自动测量 10 段四肢（左右大腿、小腿、上臂、小臂、手掌）真实包围盒中心偏移与近端/远端半径 `(rStart, rEnd)`，覆盖 `>= 99.4%` 真实皮肤顶点，彻底消灭经验常数椭球偏瘦与膝盖/肩头收尖问题（新角色/新体型自动适配，零硬编码常数）。
- **GPU 常驻 14 碰撞体与层间弯曲保护**：
  - `LIVE_MAX_GARMENT_ELLIPSOIDS` 扩至 **14**（新增左右小腿 `left/right_shin` 与双手掌 `left/right_hand`）；移除 `u_morphActivity > 0.01` 硬门槛，`worn` 态常驻以 `0.65x` 温和余量保护并平滑过渡至 `1.0x`，叠加 `u_layerClearanceBias`（按衣层与 `sitFactor` 动态保距）防止坐姿屈膝/弯腰时内层反穿外层。
- **动态坐姿检测与裙面感知手部 IK（`detectSittingAndLapContext` + `buildGarmentAwareHandIkColliders`）**：
  - 自动从 `Hips` 落差与大腿前倾角计算 `sitFactor`、`seatPlaneY` 与跨双腿坐姿裙面桥 `lapBridgeEllipsoid`；
  - `LiveRigController._applyAntiPenetrationIK()` 纳入真实拟合双大腿胶囊与坐姿裙面桥（穿裙/连衣裙时外扩裙面厚度并启用垂直上推偏置 `pushUpBias`），使 `sit_idle` 双手稳定落于裙面上方 `+8–14mm`（横向偏移 `<= 1mm`），不再捅穿裙摆。

## 4. 方案 C：60Hz 实时 XPBD 悬垂布料解算器（与方案 B 动态 Pin 协同）
- **`isXpbdHangingClothPart(partId)`**：自动覆盖所有裙装（`bottom_skirt_*`）、连衣裙（`dress_*`）与披风/斗篷（`outerwear_cloak` / `*cape*`）。
- **轻量化代理笼 + 动态 VBO 流式渲染**：
  - 自动构建 `24×9` 圆柱/披风代理粒子笼（<= 216 粒子，4 次 XPBD 子步含结构/剪切/二跳弯曲/软引导约束，零每帧 GC 分配）与 4-近邻 IDW 网格映射；
  - **方案 B -> 方案 C 联动**：锚定区（裙腰头、连衣裙上身、披风颈肩上 12%）硬锁方案 B 蒙皮/形变位置；自由悬垂区在 `worn` 态下受重力、14 居中锥形胶囊、坐姿裙面桥与坐面 `y >= seatPlaneY` 实时解算；当触发 `hem_lift`/`back_hem_lift` 时，被掀半球自动抬升动态 Pin 刚度（`-> 0.90`）保持 `#034` 捏角外翻，而未掀背面仍保持实时 XPBD 垂坠；
  - `LiveGBufferRenderer` 仅在非拾取主 Pass 步进一次并经 `gl.bufferSubData` 写入复用的 `DYNAMIC_DRAW` VBO（`u_hasSkin=0`），同时保留 `u_morphAoBlend` 与 `u_morphActivity` 完整驱动 `#032` 动态折痕 AO 与背面内衬着色；角色/动作切换及姿态导入时自动 `resetXpbdCloth()` 防止瞬移炸布；`window.ZoetropeStage` 暴露 `setLiveXpbdClothEnabled` 与 `getLiveXpbdStats`。
