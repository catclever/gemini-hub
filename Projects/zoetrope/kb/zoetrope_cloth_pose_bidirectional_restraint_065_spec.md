---
title: Zoetrope 动作×服装双向张力约束、可控弹力与极限姿态防撕裂规范 (#065)
description: '#065 Cloth-Pose Bidirectional Tension Restraint, controllable fabricElasticity,
  split sitting-detector fix, zero-GC PoseClothHints, Class B extreme-pose ride-up/limb-escape
  & adaptive swept substeps, and future-ready custom bondage RestraintPair API (49/49
  tests + Chrome Sheet R verified).'
date: '2026-12-24'
---

# Zoetrope 动作×服装双向张力约束、可控弹力与极限姿态防撕裂规范 (#065)

- **关联任务**：`cloth_pose_bidirectional_restraint_and_extreme_pose_065`（已合入并提交 `in_review`，前置服务 `#064` 半褪重锚定与未来捆绑/束缚系统）
- **核心模块**：`web/live_cloth_restraint.js`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/index.html`、`Tests/test_cloth_pose_restraint_065.py`、`Tests/visual_regression_harness.py`

## 1. 模块边界与同步 DI 契约
- **纯 ES 无环 DAG**：`web/math3d.js` → `web/live_cloth_restraint.js`（零 DOM/WebGL/window/fetch 依赖）→ 经由 `web/player.js` 顶部同步导入并调用 `registerClothRestraintModule` / `registerClothRestraintModuleForRig` 注入 `web/live_cloth_xpbd.js` 与 `web/live_gbuffer.js`（严禁顶层 `await` 及在 `live_cloth_xpbd.js`/`live_gbuffer.js` 内静态 import，兼容旧 `/tmp` 沙盒单测）。
- **冻结 API 与 UI 入口**：保持 `web/player.js` **46** 具名导出与 `window.ZoetropeStage` **34** 冻结方法不变；新增冻结对象 `window.ZoetropeClothRestraint`（11 方法：`setEnabled`, `isEnabled`, `getEnabled`, `setElasticity`, `getElasticity`, `addCustomRestraint`, `removeCustomRestraint`, `clearCustomRestraints`, `getActiveRestraints`, `getPoseClothHints`, `getStats`）；UI 控件收口于折叠栏 `#live-advanced-details`（`#live-restraint-toggle-btn` 与 `#live-fabric-elasticity-slider`）。

## 2. 四项核心能力
1. **一字马坐姿误判修复 & 零 GC `PoseClothHints`**：
   - `detectSittingAndLapContext` 改为将大腿轴向投影至骨盆前向 `+Z`（有符号点积）并叠加双腿张角门控（`< 55°`），彻底根除横叉/竖叉误激活假椅面（`sit_idle` 保持 `1.000`，`160°–170°` 劈叉与 `150°` 抬腿过头 `0.000`）；
   - `evaluatePoseClothHints` 每帧零 GC 输出 `legSplitDeg`, `leftLegLiftDeg`, `rightLegLiftDeg`, `maxLegLiftDeg`, `leftHipFlexDeg`, `rightHipFlexDeg`, `leftKneeFlexDeg`, `rightKneeFlexDeg`, `leftArmRaiseDeg`, `rightArmRaiseDeg`, `kneeSepDistM`, `ankleSepDistM`, `supportLeg`, `isInverted`, `pelvisFwd`, `pelvisUp`, `scaleH`（供 `#064` 直接消费）。
2. **通用骨骼双向张力约束（硬拉停 + 未来捆绑底座）**：
   - 统一 `RestraintPair` 协议支持**骨-骨**与**骨-世界锚点（`worldAnchor`）**约束：`{ id, boneA, boneB, worldAnchor, restDistM, elasticityRatio, stiffness, mode: "hard_stop", category, sourceId }`；
   - 自动按穿脱态挂载：`knee_ankle` (`halfOff >= 0.72`) → `(LeftFoot, RightFoot)`、`mid_thigh/knee_pass` → `(LeftLeg, RightLeg)`、`bottom_skirt_pencil` 穿好态极端跨步 → `(LeftLeg, RightLeg)`、`arm_crook` (`halfOff >= 0.65`) → `(ForeArm, Spine2)`；同时支持外部/未来捆绑道具通过 `addCustomRestraint` 注入任意双腕/腕-腰/腕-踝/环境锚点约束对；
   - 在 `LiveRigController.evaluate()` 的 `_applyUserLimbIK` 与 `_applyAntiPenetrationIK` 之间执行 `_applyClothPoseRestraints()`（2-bone 末端 IK + 精确双球交线膝/肘投影），交互拖拽超限时呈现清晰的**硬拉停（Anchor-Clamped Hard Stop）**手感。
3. **有限可控弹力（构图优先）**：
   - `FABRIC_ELASTICITY_PROFILES` 按材质克制分档：`restraint_rigid (0.02)`、`stiff_tailored (0.08)`、`crisp_pleated (0.14)`、`soft_flowy (0.18)`、`knit_drape (0.22)`，并支持 `[0.0, 0.45]` 全局覆写；在 `L <= L_rest * (1 + elasticity)` 区间内优先保持套腿/束缚完整构图。
4. **Class B 极限姿态安全兜底与自适应扫掠**：
   - 非束缚态或解除束缚且超限时，目标层衰减跨腿 `50/50` DQS 拉扯并平滑切入**动态上滑退让（Ride-Up）**（常规站/坐姿严格 `rideUp.active === false` 恒等），`#057` 修正层按 LRA 测地长度执行**肢体脱出（Limb Escape）**门控消除死锁撕裂；
   - 单帧肢体角位移 `> 12°` 自动提升帧间扫掠子步（至多 6 步）防止快踢穿隧。

## 3. 验收基线
- 自动化单测：**49/49 全部通过**（`#065` 5/5、`#063` 5/5、`#062` 5/5、`#057` 4/4、`#058` 11/11、`#060` 5/5、`#041` 7/7 联合 `25.721s` + 独立 P2 `#055` 7/7 40/40 指标 `14.458s`）。
- Chrome WebGL2 视觉矩阵 `Tests/visual_regression_harness.py --sheets A,B,C,D,R --static-pose-rms`：`console_errors = 0`, `failed_requests = 0`，Sheets A/B/C/D 零退化，Sheet R（`sheet_cloth_restraint_065.jpg`）逐帧目视通过。
