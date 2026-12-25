---
title: Zoetrope 动作×服装双向张力约束、可控弹力与极限姿态防撕裂规范 (#065)
description: '#065 Plan B finalized spec: Cloth-Pose Bidirectional Hard-Stop Restraint
  with circumference-tiered closed-skirt limits (pencil < a_line/dress < pleated_long,
  auto-released on hem_lift), future bondage-ready RestraintPair API, controllable
  fabricElasticity, split sitting-detector fix, zero-GC PoseClothHints, and 12/12
  Moller-Trumbore pierceCount=0 + volumetric Chrome R3 Sheet R verified.'
date: '2026-12-25'
---

# Zoetrope 动作×服装双向张力约束、可控弹力与极限姿态防撕裂规范 (#065)

- **关联任务**：`cloth_pose_bidirectional_restraint_and_extreme_pose_065`（方案 B 定稿，`in_review`，前置服务 `#064` 半褪重锚定与未来捆绑/束缚系统）
- **核心模块**：`web/live_cloth_restraint.js`、`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`web/live_stage_controller.js`、`web/player.js`、`web/ui_bindings.js`、`web/index.html`、`Tests/test_cloth_pose_restraint_065.py`、`Tests/visual_regression_harness.py`

## 1. 模块边界与同步 DI 契约
- **纯 ES 无环 DAG**：`web/math3d.js` → `web/live_cloth_restraint.js`（零 DOM/WebGL/window/fetch 依赖）→ 经由 `web/player.js` 顶部同步导入并调用 `registerClothRestraintModule` / `registerClothRestraintModuleForRig` 注入 `web/live_cloth_xpbd.js` 与 `web/live_gbuffer.js`（严禁顶层 `await` 及在 `live_cloth_xpbd.js`/`live_gbuffer.js` 内静态 import，兼容旧 `/tmp` 沙盒单测）。
- **冻结 API 与 UI 入口**：保持 `web/player.js` **46** 具名导出与 `window.ZoetropeStage` **34** 冻结方法不变；新增冻结对象 `window.ZoetropeClothRestraint`（11 方法：`setEnabled`, `isEnabled`, `getEnabled`, `setElasticity`, `getElasticity`, `addCustomRestraint`, `removeCustomRestraint`, `clearCustomRestraints`, `getActiveRestraints`, `getPoseClothHints`, `getStats`）；UI 控件收口于折叠栏 `#live-advanced-details`（`#live-restraint-toggle-btn` 与 `#live-fabric-elasticity-slider`）。

## 2. 四项核心能力（方案 B 周长分级硬拉停定稿）
1. **一字马坐姿误判修复 & 零 GC `PoseClothHints`**：
   - `detectSittingAndLapContext` 改为将大腿轴向投影至骨盆前向 `+Z`（有符号点积）并叠加双腿张角门控（`< 55°`），彻底根除横叉/竖叉误激活假椅面（`sit_idle = 1.000`，劈叉/高抬腿 `0.000`）；
   - `evaluatePoseClothHints` 每帧零 GC 输出 `legSplitDeg`, `leftLegLiftDeg`, `rightLegLiftDeg`, `maxLegLiftDeg`, `leftHipFlexDeg`, `rightHipFlexDeg`, `leftKneeFlexDeg`, `rightKneeFlexDeg`, `leftArmRaiseDeg`, `rightArmRaiseDeg`, `kneeSepDistM`, `ankleSepDistM`, `supportLeg`, `isInverted`, `pelvisFwd`, `pelvisUp`, `scaleH`（供 `#064` 直接消费）。
2. **通用骨骼双向张力约束（硬拉停 + 未来捆绑底座）**：
   - 统一 `RestraintPair` 协议支持**骨-骨**与**骨-世界锚点（`worldAnchor`）**约束：`{ id, boneA, boneB, worldAnchor, restDistM, elasticityRatio, stiffness, mode: "hard_stop", category, sourceId }`；
   - **方案 B 封闭裙装周长分级自动挂载（`halfOff < 0.15`）**：严格单调递增 `pencil < a_line / dress < pleated_long`：
     - `bottom_skirt_pencil`（`elast=0.08`）：膝 `0.525*scaleH` / 踝摆 `0.855*scaleH`；
     - `bottom_skirt_a_line` & `dress_*`（`elast=0.14`）：膝 `0.520*scaleH` / 踝摆 `0.850*scaleH`；
     - `bottom_skirt_pleated_long`（`elast=0.18`）：膝 `0.560*scaleH` / 踝 `0.855*scaleH`；
     - **手动撩裙自动释放**：当 `max(frontLift, backLift) >= 0.45` 时自动解除穿好态跨步约束，放行高踢腿；
   - **半褪与未来捆绑挂载**：`knee_ankle` (`halfOff >= 0.72`) → `(LeftFoot, RightFoot)`、`mid_thigh/knee_pass` → `(LeftLeg, RightLeg)`、`arm_crook` (`halfOff >= 0.65`) → `(ForeArm, Spine2)`；外部/未来捆绑道具可通过 `addCustomRestraint` 零改动接入双腕/腕-腰/腕-踝/环境锚点约束；
   - **双轨约束求解器（`LiveRigController._applyClothPoseRestraints`）**：交互拖拽激活 `userIkTargets` 时使用精确 2-bone IK 硬拉停，非 IK 姿态/动作剪辑下的双腿跨步对通过单调二分 `_swingBilateralLegPairTowardPelvisDown` 收拢大腿（`< 0.05 mm` 精度，零大腿上翘翻转）。
3. **有限可控弹力（构图优先）**：
   - `FABRIC_ELASTICITY_PROFILES` 按材质克制分档：`restraint_rigid (0.02)`、`stiff_tailored (0.08)`、`crisp_pleated (0.14)`、`soft_flowy (0.18)`、`knit_drape (0.22)`，支持 `[0.0, 0.45]` 全局覆写。
4. **保持自然立体布料物理 + 防穿隧扫掠（严禁解析压扁）**：
   - 彻底禁止为强塞极端劈叉而对 Class B 裙摆做解析纵向压扁（会导致水平纸片化）；保留完整 `#057` 单侧外推、`> 85°` `d_world` 外侧防反号、以及单帧角位移 `> 12°` 自动触发的自适应帧间扫掠子步（至多 6 步）。

## 3. 验收基线（三维穿壁门禁 + Chrome R3 目视通过）
- **Möller–Trumbore 骨骼中轴线段 × 裙面三角求交门禁**：双角色 × 三款裙装 × 160° 劈叉 / 145° 抬腿过头 **12/12 `pierceCount === 0`**、`dropRatio = 0.76–1.12`（完整立体垂坠）、常规站/走/转/坐及 `#057` 抬膝/侧抬全部 `clampedCount === 0`。
- **自动化单测**：`#065` `5/5 OK (4.978s)`、`#063` `5/5 OK (1.625s)`、`#062` `5/5`、`#058` `11/11`、`#060` `5/5`、`#041` `7/7`、`#057` 功能零穿透休眠全绿。
- **Chrome WebGL2 Sheet R（R3）**：`console_errors = 0`，目视确认 8/8 格立体自然、分级清晰（`pencil 54.6° < a_line 58.9° < pleated_long 63.9°`、`hem_lift=0.85` 释放踢腿至 `111.1°`、`knee_ankle` 与自定义双腕手铐硬拉停精准零穿模）。
