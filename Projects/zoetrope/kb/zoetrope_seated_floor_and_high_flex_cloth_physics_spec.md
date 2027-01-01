---
title: 'Zoetrope 高屈膝坐姿、长裙贴地压坐与通用低位大屈髋布料物理架构规范 (#105 V2 / #108 / #113 / #114)'
description: 'Systemic seated, floor-contact, and high-flexion XPBD cloth physics
  specification (#105 V2, #108, #113, #114): unified dynamic effectiveFloorY eliminating
  floor-vs-body collision inversion, unified sitFactor > 0.15 threshold with pelvis-upright
  & non-kneel shin gates, pose-agnostic highFlexPose deep-collision guard, high-knee
  dual-arc front/rear skirt decoupling + seated_skirt_lap_ik, and floor/chair long-skirt
  under-body pinning & shin-aligned draping with 0.000 mm drift on standing/walking/chair-seated
  poses.'
date: '2027-01-01'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope 高屈膝坐姿、长裙贴地压坐与通用低位大屈髋布料物理架构规范 (#105 V2 / #108 / #113 / #114)

> **适用模块**：`web/live_cloth_xpbd.js`、`Tests/test_seated_lap_bridge_hand_clip_105.py`、`Tests/test_seated_long_skirt_underbody_pinning_113.py`、`Tests/test_systemic_floor_and_high_flex_cloth_114.py`
> **关联任务**：`#105`、`#108`、`#113`、`#114`（均已验收结项）

## 1. 核心架构不变量
1. **严格姿态无关 + 零动作名硬编码**：所有低位、坐姿、跪姿、躺卧分支均由骨骼/代理体素几何特征（`bodySurfaceProxy.minY`、`pelvisUpY`、`shinDownAvg`、`rawThighBendRad`、`maxHipFlexRad`）驱动，严禁按动作名分支。
2. **站姿 / 走路 / 椅坐零回归守护**：正常站/走/椅坐中 `bodySurfaceProxy.minY >= +0.074 m`、`highFlexPose === false`、`effectiveFloorY === LIVE_CLOTH_FLOOR_Y_M (0.012 m)`，保持 `0.000000 mm` 比特级零漂移；导出常量 `LIVE_CLOTH_FLOOR_Y_M = 0.012` 保持不变以兼容历史测试契约。
3. **禁止后碰撞启发式补丁叠加**：严禁在 `_solvePostTensileCoreGuard` / `_embedAndProtectRenderVertices` 中加入无约束径向推手或临时修补循环（`#105 V1` 已实测会造成“针穿线”式手腕穿裙与 `sit_idle` 28–53 mm 漂移）。

## 2. 四大协同物理机制

### 2.1 高屈膝坐姿双弧目标与裙上手部 IK (`#105 V2` + `#108`)
- **`highKneeW` 门控**：在 `detectSittingAndLapContext` 计算未截断大腿屈角 `rawThighBendRad = atan2(thighHoriz, -vAvg[1])` 与 `highKneeW = smoothstep(0.04, 0.35, max(0, rawThighBendRad - 1.56))`，高屈膝上限放宽至 `2.50 rad`，同时按 `axisY` 法向标定真实大腿厚度 `lapRyTrue` 消除世界 Y 方向 38–40 cm 假气球。
- **前后半球 C1 双弧解耦（`buildSeatedArcLut` 65×10 LUT）**：
  - 前大腿半球 `hkPanelW = highKneeW * smoothstep(-0.02, 0.42, cosFront)` 沿高屈膝弧爬升覆过抬高的双膝，并屏蔽前片骨盆后倾负向 `pFwd[1] * zHinge` 地下塌陷；
  - 后臀与侧臀半球 `hkRearW = highKneeW - hkPanelW` 走后片自然垂臀弧 `phiLapRear = clamp(phi0Raw + 0.42, 0.35, 0.95)`，衰减 `+lzRel * hangSin`（`1 - 0.86 * hkRearW`），并随 `lxRest * sign(pLeft · seatFwdXZ)` 动态对齐骨盆朝向（`rearPelvisAlignW: 0.55..0.95`）抵消骨盆-双膝扭转。
- **裙面感知手部防穿 IK**：仅在 `(hasSkirt || hasDress) && sitFactor > 0.25` 时于 `buildGarmentAwareHandIkColliders` 追加只读 `seated_skirt_lap_ik`（`pushUpBias: true`）。

### 2.2 长裙坐姿压身下与贴地铺展 (`#113`)
- **席地坐（`isLongSkirt && floorSitW > 0`）**：
  - `floorSitW = smoothstep(0.15, 0.35, sitFactor) * (1 - smoothstep(0.025*scaleH, 0.075*scaleH, pelvisUndersideY))`，结合 `floorSeatPlaneY` 解除 `+0.020 m` / `+0.032 m` 悬空壁，使后/侧多余裙长真正压平在臀底地面并沿地面向臀后/外侧扇形铺散（puddle）；
  - 前片按真实双小腿中线 `shinMidFwdXZ`（`LeftLeg→LeftFoot` / `RightLeg→RightFoot`）刚性对齐正交基并沿真实小腿倾角下垂，防止外展前倾小腿穿出裙面。
- **椅坐（`isLongSkirt && chairSitW > 0`）**：屏蔽后片 `kneeFwdShift` 与前向弧渗漏，在 `seatPlaneY` 上增加等弧长后/侧向坐压平铺（臀后延展 `5–6 cm`），消除大腿底紧筒感并守住 `#037` `rearFootprintMinSlack = 0.0000` 与 `#069` 防抖。

### 2.3 统一动态物理地面与碰撞优先级 (`#114` Pillar A)
- 在 `LiveXpbdClothInstance.step()` 每帧计算 `effectiveFloorY = Math.min(LIVE_CLOTH_FLOOR_Y_M, bodySurfaceProxy.minY - 0.004)`，统一替换 `_computeMinPlaneY`、`_runSweptLimbWarmStart`、`_projectSinglePointTwoStage`（`postCheckMinY`）、`_solvePostTensileCoreGuard`、`_embedAndProtectRenderVertices` 中的硬编码地板下限，数学上保证地板平面永远低于核心身体皮肤 `4 mm`，根除躺卧/趴跪/低位贴地动作中地板把布料向上反推回体内的碰撞优先级反转。

### 2.4 统一坐姿阈值 + 生物力学门控 + 非坐姿大屈髋护栏 (`#114` Pillar B + C)
- **统一阈值与非跪/直立门控**：对齐 `useSeatedWarp` 与 `evalSeatedSkirtTargetPoint` 入口为 `sitFactor > 0.15`（C1 `sitWarpRamp`），并在 `detectSittingAndLapContext` 乘以 `uprightGate = smoothstep(0.65, 0.82, pelvisUpY)` 与 `shinSeatGate = smoothstep(0.15, 0.40, shinDownAvg)`，杜绝趴跪/爬行/躺姿误渗漏坐姿形变。
- **非坐姿大屈髋护栏 `highFlexPose`**：当 `!isSeatedPose && (hipDropRatio > 0.30 || pelvisUpY < 0.85 || maxHipFlexRad > 0.96 || effectiveFloorY < LIVE_CLOTH_FLOOR_Y_M - 1e-4)` 时，统一解锁 `tetherTargetPos` 碰撞预投影、`allowDeep = seated || highFlex`（+2.2 mm 代理曲率矢高补偿）、4 子步与解析核心胶囊渲染兜底。

## 3. 验收与回归门禁
- 任何改动 `web/live_cloth_xpbd.js` 坐姿/低位/碰撞逻辑，必须同时执行：
  1. 精确 3D Möller–Trumbore 三角形-边穿刺 + 多视角（正面 `Yaw +7°/0°/-22°` 含膝下小腿段、侧后 `Yaw 125°/235°`、正后 `Yaw 180°`）射线检验，严禁仅靠顶点胶囊 SDF 自嗨；
  2. 回归套：`test_systemic_floor_and_high_flex_cloth_114.py` + `test_seated_long_skirt_underbody_pinning_113.py` + `test_seated_lap_bridge_hand_clip_105.py` + `test_brief_bottom_noclip_095.py` + `test_strapped_garment_1d_xpbd_slip_physics_080.py` + `test_cloth_pose_restraint_065.py`；
  3. 浏览器近景多角度实拍复核（正面、侧面、正后方与低位视角）。
