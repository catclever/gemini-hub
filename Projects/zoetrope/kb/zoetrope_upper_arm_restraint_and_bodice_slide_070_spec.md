---
title: Zoetrope 上装半褪三段连续手臂硬停束缚与衣身张力滑动规范 (#070)
description: '#070 Continuous 3-tier upper-arm restraint (0-25% worn, 25-60% off_shoulder,
  60-85% arm_crook, 85-100% wrist_bind) with strict single-sided 0.000mm opposite-arm
  clamping, zero sleeve slip-off across 0-100% under restraint ON (slip fallback raised
  to >=0.45 for restraint OFF / open-front cardigan), tangential torso bodice fabric
  slide (u_upperTensionSlide, <1e-4m GLSL/JS parity), exemptions, 32/32 tests + Chrome
  QA verified.'
date: '2026-12-25'
---

# Zoetrope 上装半褪三段连续手臂硬停束缚与衣身张力滑动规范 (#070)

## 1. 背景与设计目标
针对闭合有袖上装（`top_puff_sleeve`、`top_sailor_blouse`、闭合 `top_*`/`dress_*`）在半褪状态下的抬臂物理表现，将原 `#065` 过宽的高位 `Spine2` 肘部约束升级为**全程 `25%–100%` 三段连续单侧硬停束缚 + 躯干切向衣身张力滑动**，并与 `#064` 抬臂袖口脱出形成对称双模式物理闭环：
- **`⛓️ 动作反向约束: 开`（默认）**：闭合有袖上装在 `0%–100%` 全程**零袖口脱出**，随半褪程度平滑收紧手臂抬起上限，衣身沿腰肋朝受力臂自然滑动贴合；
- **`⛓️ 动作反向约束: 关`（或前襟敞开的开衫 `front_open >= 0.35`）**：束缚与衣身滑动归零，且抬臂脱出兜底门槛抬高至 `halfOff >= 0.45`（消除 `15%–44%` 过早误脱），由 `#064` 贴肋垂挂保底避免撕裂。

## 2. 核心架构与标定参数
1. **上下文透传与豁免分类（`web/live_stage_controller.js` + `web/live_cloth_restraint.js`）**：
   - `_computeLiveActiveGarmentContext` 在每条 `garmentStates` 透传 `frontOpen`、`undressDir`、`isOneShoulder`；
   - `inferMorphSliderValuesFromState` 补齐 `front_open`（`front_open`/`wide_open`/`wide_open_arm_crook` -> `1.0`，`slightly_open` -> `0.45`）；
   - `isClosedSleevedUpperGarment()` 自动豁免 `cloak`/`cape`、无袖款（`camisole`/`tube_top`/`bralette`/`sleeveless`）、前襟敞开外套/开衫（`frontOpen >= 0.35`）及单侧滑落（`one_shoulder`/`left_shoulder`/`right_shoulder`/`isOneShoulder`）。
2. **三段连续单侧硬停束缚（`web/live_cloth_restraint.js` + `web/live_gbuffer.js`）**：
   - **`0%–25%`（正常穿着）**：0 臂部约束、0 滑动、0 脱出，自由抬臂；
   - **`25%–60%`（`off_shoulder` 一字肩/上臂段，覆盖 `50%`）**：锚定 `mixamorig:Spine1`，`elbowTorsoRest` 由 `1.04 → 0.86 * restElbowSpine1`、`elbowSepRest` 由 `0.96 → 0.845 * restElbowSep` 连续过渡（`50%` 抬臂上限 ~`53°–54°`）；
   - **`60%–85%`（`arm_crook` 肘弯段）**：保持 `Spine1` 锚点，`0.86 → 0.82` & `0.845 → 0.80`（`72%` 上限 ~`44.5°–44.7°`）；
   - **`85%–100%`（`wrist_bind` 手腕锁缚段）**：肘部下移收紧至 `mixamorig:Spine`（`0.78 → 0.74`），并叠加 `LeftHand/RightHand <-> mixamorig:Hips`（`0.705 → 0.68`）与双腕跨距 `LeftHand <-> RightHand`（`0.74 → 0.71`）（`92%` 上限 ~`36.1°–36.8°`，手位低于腰线）；
   - **严格单侧硬停**：通过 `activeDraggedHandle`、`activeIkHandles` 与 `leftArmRaiseDeg/rightArmRaiseDeg` 非对称度强制 `wMoving = 1.0, wAnchor = 0.0`，确保拖拽单侧手/肘时对侧手臂位移精确 **`0.000 mm`**；复用现有「面料弹力」滑块实时调节松紧（零新增 UI）；
   - **肘先于腕耦合与肩部滚转剥离**：`_applyClothPoseRestraints` 在肘部被钳制时恢复锁骨预旋转并剥离过顶 IK 残余轴向滚转，消除腋下撕裂（`xiaoan_full` `maxSeamCm` 由 `8.62 cm / 18 torn` 降至 `3.93 cm / 0 torn`）。
3. **非对称衣身张力滑动（`web/live_cloth_restraint.js` + `web/math3d.js` + `web/live_gbuffer.js`）**：
   - 零 GC `createUpperBodiceTensionSlideScratch` / `evaluateUpperBodiceTensionSlide` 计算 `tensionL/R` 与躯干局部滑移 `u_upperTensionSlide = vec4(slideX_m, slideY_m, tensionAmt, activeFlag)`（`|slideX_m| <= 0.024 * scaleH`，`0 <= slideY_m <= 0.011 * scaleH`，`halfOffGate = smoothstep(0.25, 0.55, maxUpperHalfOff)`）；
   - 在 `LIVE_GBUFFER_VERT_SRC` Step 2d 沿躯干圆柱切向包裹滑动，严格排在 `#066` 14 锥形胶囊防穿模之前执行（零新增顶点属性、零新增片元采样器），与 `math3d.js` `applyUpperTensionBodiceSlideJS` 保持 `< 1e-4 m` 镜像一致性。
4. **与 `#064` 双模式耦合（`web/live_cloth_gravity_exp.js` + `web/live_gbuffer.js`）**：
   - `evaluateUpperSleeveSlipParams` 在 `upperArmRestraintActive || (restraintEnabled && isClosedSleevedUpper) || halfOff < 0.45` 时严格输出 `leftArmSlip01 = 0, rightArmSlip01 = 0`；保留可选参数默认 `false` 兼容 `#064` 历史单测。

## 3. 验收证据
- 自动化单测：[test_upper_arm_restraint_and_bodice_slide_070.py](file:///Users/kael/Projects/zoetrope/Tests/test_upper_arm_restraint_and_bodice_slide_070.py) 及 `#064/#065/#066/#041/#060` 回归 **32/32 OK (13.324s)**。
- 实机 Chrome 视觉验收：`20% / 50% / 72% / 92%` 四联对比图核查通过（`117.8° → 54.0° → 44.7° → 36.1°`，右手位移 `0.000 mm`，衣身滑移 `0 → 18.9 → 20.4 → 20.4 mm`，零脱出、零穿模、零撕裂），已获用户实机确认结案。
