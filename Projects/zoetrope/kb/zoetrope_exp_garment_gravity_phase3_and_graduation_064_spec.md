---
title: Zoetrope 服装世界重力垂坠 Phase 3 与转正默认开启规范 (#064)
description: '#064 Exp Phase 3 & Graduation spec: GARMENT_GRAVITY_EXP_DEFAULT=true
  with isGravityExpModuleRegistered legacy sandbox guard, sigma_halfoff dynamic slack,
  L/R independent arm-crook sleeve slip-off (22-62 deg + post-IK PoseClothHints),
  4-stage lower re-anchoring (Hips->UpLeg->Leg->Foot), Dominant-Leg Lock (zero waistband
  spikes), Class B XPBD halfOff unfreeze (Moller-Trumbore pierceCount=0), and full
  52-test + Chrome Sheet E3 verification.'
date: '2026-12-25'
---

# Zoetrope 服装世界重力垂坠 Phase 3（半褪动态余量、四段重锚定与转正默认开启）规范 (#064)

## 1. 目标与转正状态
- **实验转正（Graduated to Production Default ON）**：
  - `web/live_cloth_gravity_exp.js` 与 `web/live_cloth_xpbd.js` 中 `GARMENT_GRAVITY_EXP_DEFAULT = true`；
  - `web/player.js` 初始化 `_liveGarmentGravityExpEnabled = _gravityExpMod.GARMENT_GRAVITY_EXP_DEFAULT`（`true`）；
  - `web/index.html` `#live-gravity-exp-toggle-btn` 默认 `aria-pressed="true">🪶 重力垂坠物理: 开`；
  - `web/live_cloth_xpbd.js` 导出 `isGravityExpModuleRegistered()`，`web/live_gbuffer.js` 将 `gravExpOn` 与 `effMaxAmp` 门控为 `Boolean(this.garmentGravityExpEnabled) && isGravityExpModuleRegistered()`，确保无可选模块的旧 `/tmp` 单测沙箱（`#055/#057/#058`）继续保持 bit-identical 基线。
- **架构与红线不变量**：
  - 严格无环纯 ES DAG：`web/math3d.js` → `web/live_cloth_gravity_exp.js` → `web/player.js` 同步 DI 注入 `registerGravityExpModule`（零顶层 `await`，零静态 import 回环）；
  - 冻结契约零变更：`web/player.js` 46 命名导出、`window.ZoetropeStage` 34 冻结方法、`window.ZoetropeClothRestraint` 11 冻结方法、`window.ZoetropeGravityExp` 4 冻结方法、Pass 1 `<= 8` samplers、`staticVao <= 16`（`location 14 = a_drapeParam`）。

## 2. Phase 3 五大核心支柱
1. **上装半褪动态松弛余量 (`sigma_halfoff`)**：
   - 在直立零倾角下保持精确 `0.000 mm` 恒等性；前倾/俯身时按 `halfOff` 连续释放胸前/下摆重力余量；与 `hem_lift` 干净解耦；仰卧时结合 `#066` 锥形胶囊实现零穿模支撑。
2. **左右独立上装臂弯重锚定与抬臂袖口脱出 (`evaluateUpperSleeveSlipParams`)**：
   - 解决 `top_puff_sleeve` / `top_sailor_blouse` / `outerwear_cardigan` 在 `arm_crook` 半褪状态下抬单臂导致的袖窿撕裂与横向拉丝；
   - `armSlipSide = smoothstep(22°, 62°, armRaiseDeg)` 与 `halfOffRamp = smoothstep(0.15, 0.40, upperHalfOffAmt)` 协同，抬臂侧袖身平滑重锚定回 `Spine2` 肋侧垂挂（`emptyHangMask` 严格门控于静态 A-pose 之上以保 `0.000 mm` 恒等），低垂侧袖身继续自然挂在肘弯；
   - `LiveRigController.evaluate()` 中 `evaluatePoseClothHints` 调至 `_applyAntiPenetrationIK()` 之后执行，确保实时 IK 拖拽手臂/腿部的姿态提示与最终骨骼矩阵 100% 同步。
3. **四段式下装连续重锚定 (`Hips → UpLeg → Leg → Foot`) 与悬空脚踝垂坠 (`evaluateAnkleDropGravityState`)**：
   - `mid_thigh`（`halfOff ∈ [0.25, 0.64]`）无断崖连续绑定 `UpLeg`，移除二值跳变阈值 `effDownAnchorT > 0.10`；
   - `knee_ankle` 抬脚/悬空时按脚踝重力方向产生 `> 10 mm` 自然下垂，着地脚保持 `0.000 mm` 恒等且受 `>= 0.012 m` 地面保护。
4. **单腿主导锁定 (`Dominant-Leg Lock`, `evaluateLowerLegSplitDegradeParams`)**：
   - 当 `#065` `clothRestraintEnabled === false` 且大劈叉/外展腿时，非分叉裙装锁定至主导/支撑腿，逃逸腿仅对逃逸侧槽位衰减 `#057` 顶起拉扯并沿骨盆胶囊斜向滑脱，彻底消除跨腿横拉尖刺与橡皮筋拉丝；
   - 当 `#065` `clothRestraintEnabled === true` 时完整保留双向硬停约束；分叉裤装/短裤保持严格左右裤管独立隔离。
5. **Class B 实网格 XPBD 半褪解冻与 Möller–Trumbore 零穿透**：
   - `mid_thigh` / `halfOff` 裙装平滑解冻 XPBD 自由度并受 `#066` 锥形胶囊与分层体表代理约束，3D Möller–Trumbore 射线穿透 `pierceCount === 0`、静止自动休眠（`rms = 0.0`）、步进预算 `<= 2.5 ms`。

## 3. 验收证据
- 单元测试全绿：`test_exp_garment_gravity_phase1_062` (5/5)、`test_exp_garment_gravity_phase2_063` (5/5)、`test_exp_garment_gravity_phase3_064` (7/7，含精确 Live IK 复现门禁 `test_07`)、`test_garment_overhaul_p2_055` (7/7)、`test_stage_consolidation` (7/7)、`test_stage_ui_slim_060`、`test_cloth_pose_restraint_065` (5/5)、`test_garment_fit_and_tapered_capsule_066` (4/4)、`test_volumetric_skin_compression_067` (7/7)。
- Chrome 视觉验收：`Sheet E3`（`E3.1`–`E3.6`，含 Live IK `arm88 + skirt55` 精确复现场景）`console_errors = 0`、`failed_requests = 0`，用户实机验收通过并批准转正。
