---
title: Zoetrope 通用肢体顶起布料机制规范 (#057)
description: '#057 Pose-Agnostic Limb-Lifting Cloth mechanism for Class B hanging
  garments (cloaks lifted by raised arms + skirts/dresses lifted by raised legs):
  rest A-pose one-sided limb binding, twist-free cloak arm-wing ride targets with
  forward-reach slit gate, 10-step swept warm-start & substep interpolation, and 3-ring
  lift diffusion before outer backstop.'
date: '2026-12-24'
---

# Zoetrope 通用肢体顶起布料机制规范 (#057)

- **关联任务**：`pose_agnostic_limb_lifting_cloth_057`（已验收结项，衔接 `#053–#056` 服装变形重构）
- **核心文件**：`web/live_cloth_xpbd.js`、`web/live_gbuffer.js`、`Tests/test_pose_agnostic_limb_lifting_057.py`

## 1. 适用范围与分层隔离
- **仅作用于 Class B 垂坠布料**：裙装、连衣裙腰下裙摆、披风（`outerwear_cloak`）等真实网格受限 XPBD 部件。
- **严格排除**：Class A 贴身裤装/短裤/紧身上衣/内衣，以及 Class A+ 泡泡袖/水手服袖（`isXpbdHangingClothPart === false`），确保贴身衣物不被顶起逻辑污染。

## 2. 四项通用核心机制
1. **静止姿态侧向绑定与单侧定向推出**
   - `evaluateRestWorldEllipsoids` + `LiveRigController.getRestWorldEllipsoids14()` 提供静止 A-Pose 下的 14 个四肢碰撞体；
   - `_ensureRestLimbSideBinding`（懒初始化扁平 `TypedArray`）在首次初始化时记录每个布料顶点相对各肢体胶囊体的自然外侧方向；
   - 肢体大幅穿插时始终沿静止绑定的自然外侧单侧推出，防止布料反折或翻转到手臂/大腿下侧。
2. **披风无扭转肩枢轴“翼面随动”目标 (`_applyCloakArmWingRideTargets`)**
   - 背景：`outerwear_cloak.glb` 仅受 Neck/Spine 骨骼蒙皮（0% 手臂权重），静止侧翼略偏于手臂后方（`-Z`），单靠定向推出易在抬手时滑向臂后。
   - 方案：基于无扭转肩枢轴手臂摆动计算披风翼面背侧抬升目标（`u0.y >= 0.72` + 领口 LRA 约束范围）；
   - 前伸门控（`fwdReachFade`）：向前伸手动作（如 `sip_tea`）时衰减翼面随动，确保前臂自然从胸前开衩探出。
3. **扫掠式热启动与帧间子步插值**
   - 切换姿态或 Reset 时执行 10 步 `Rest A-Pose -> Target Pose` 扫掠推演；
   - 非 Reset 帧间（`!didReset`）对子步中的四肢碰撞体做平滑插值，避免高角速度摆动穿隧。
4. **3 环抬升扩散 (`particleLimbLift`)**
   - 将被肢体顶起的接触信号沿网格拓扑向外扩散 3 环；
   - 在外层碰撞兜底**之前**衰减 `pinStrength` 并放宽 `maxDist`，使周围布料形成自然帐篷状垂褶，同时不破坏静止休眠（`rms = 0.00000`）。

## 3. 验收基线
- 专项单测：`Tests/test_pose_agnostic_limb_lifting_057.py` 独立运行 **`4/4 OK`（`6.199s`）**（`xiaoan`/`kaelina` 侧平举翼面外展 `+13.3/+14.7 cm`、挥手抬升 `+185.7/+182.1 mm`、站姿抬膝 `+117.2–188.5 mm`、侧抬腿 `+61.8–132.2 mm`，全部 `0.00 mm` 穿透、`rms=0` 休眠）。
- 回归基线：`p0_053` `3/3 OK`、`p2_055` `7/7 OK`（40/40）、`test_live_xpbd_cloth_037` 独立运行 `6/6 OK`（`4.372s`）；Chrome `p57_verify_2/`（`0` console errors）验证抬手顶披风、前开衩探出、抬腿顶裙装及 8 组 `sit_idle` 回归零退化。
- 注意：联合批跑多个重型单测时可能出现偶发冷 JIT 耗时波动（`4.09–4.20 ms`），判断性能是否达标应以独立运行套件为准。
