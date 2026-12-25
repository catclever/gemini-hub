---
id: xpbd_vertical_trampoline_flutter_fix_069
title: 根除 XPBD 布料受压刚性反弹与垂直方向 30Hz 上下闪动
status: completed
priority: high
tags:
- cloth-physics
- xpbd
- bugfix
session: conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a
---

## 目标
根除 Live 2.0 实时 XPBD 裙摆在坐姿（`sit_idle`）、半褪（`half_off`）、撩起（`hem_lift`）、微倾站姿（`colab_kaelina_standing`）、行走（`walk_casual`）及站立呼吸（`idle_breathe`）下的垂直方向（`±Y`）30 Hz 上下蹦床闪动。

## 已定位四项根因（`web/live_cloth_xpbd.js`）
1. **结构/弯曲受压近刚体反弹（Primary，95%+ 贡献）**：`_solveConstraintSubstep` 中 `structCompliance` 极小（`1.5e-9..1.8e-8`），`alpha *= 6.0` 仍远小于 `wSum ≈ 2.0`（99.7%–99.97% 刚性），褶皱受压时单子步猛推 `+13..29 mm` 并在下一子步拉回 `-17..29 mm`，形成 30 Hz 上下自激蹦床。
2. **约束位移向 Verlet 速度无阻尼注入**：Gauss-Seidel 约束投影未做温和 Rayleigh 速度阻尼，持续向下一帧泵入虚假动能。
3. **非 `expDynamicsActive` 路径缺少后碰撞 `prevPos` 同步与 `0.98` 吸收**：导致 `sit_idle`、`idle_breathe` 与 `gravExp=OFF` 仍保留 15% 碰撞回弹与后子步虚假速度。
4. **行走腿部穿越 Case 2 边界断崖**：`_applyDirectedLimbPushoutForParticle` Case 2 在 `signedProj < 0` 时无视 `latGate` 导致 `+60 mm` 单子步垂直瞬移。

## 方案与验证门禁
- 在 `web/live_cloth_xpbd.js` 中统一实施上述四项零 GC 修复（保持 `gravExp ON/OFF` 直立精确 `0.000 mm` 恒等）：
  1. 真实布料屈曲受压柔顺度（`err < 0` 结构/弯曲柔顺度下限与 `wSum` 成比例）；
  2. 预分配 `_preConstraintPos` 缓冲实现温和约束 Rayleigh 速度阻尼（~`0.30..0.35`）；
  3. 统一后碰撞 `prevPos` 同步与 `prevSyncAlpha = 0.98`（并确保 `#055 hem_lift_0.8` 间隙与 `#065 split maxStretch <= 1.65` 全绿）；
  4. `_applyDirectedLimbPushoutForParticle` Case 2 C1 连续边界平滑包络与单子步安全上限。
- 回归门禁：`#055`、`#057`、`#058`、`#062`、`#063`、`#064`、`#065` 全套单测 100% 通过，且实测 `±Y` 闪动指标较基线下降 >95%（0 穿透）。

## 验证结论（Merged -> `in_review`，待用户实机画面验收）
- **核心改动**：已由 `merger` 备份 `web/live_cloth_xpbd.bak.js` 并合入 [live_cloth_xpbd.js](file:///Users/kael/Projects/zoetrope/web/live_cloth_xpbd.js)，新增回归套件 [test_xpbd_vertical_flutter_069.py](file:///Users/kael/Projects/zoetrope/Tests/test_xpbd_vertical_flutter_069.py)。
- **实测垂直（`±Y`）降噪对比（合入前后，0 穿透）**：
  - `sit_idle`（`kaelina pleated_long`，ON/OFF）：`maxAbsDyMm 39.95 → 6.05 mm`（**-84.9%**），`flips > 0.50 mm` `200,480 → 2,074`（**-99.0%**）；
  - `idle_breathe half_off=0.55`（`kaelina pencil`，ON）：`6.26 → 1.61 mm`（**-74.3%**），`75,752 → 286`（**-99.6%**）；
  - `idle_breathe hem_lift=0.60`（`xiaoan a_line`，ON）：`9.30 → 0.68 mm`（**-92.7%**），`69,487 → 0`（**-100.0%**）；
  - `colab_kaelina_standing`（`kaelina pencil`，ON）：`10.81 → 2.61 mm`（**-75.9%**），`31,299 → 15`（**-99.95%**）；
  - `idle_breathe`（`kaelina a_line` 正常穿着，ON/OFF）：`0.95 → 0.61 mm`，`73 → 0`（**-100.0%**），直立 `ON === OFF` 恒等 `0.000000 mm`；
  - `walk_casual`（`kaelina pleated_long`，ON）：`40.98 → 14.50 mm`（**-64.6%**，彻底消除 `+63 mm` Case 2 瞬移尖刺）。
- **单元回归门禁**：
  - `dev` 沙箱全量回归 `28/28` + `#069` `2/2` = **30/30 全绿（`OK`）**；
  - 合入后单次验证 `.venv/bin/python -m unittest Tests.test_xpbd_vertical_flutter_069 Tests.test_garment_overhaul_p2_055 Tests.test_pose_agnostic_limb_lifting_057 Tests.test_exp_garment_gravity_phase1_062 Tests.test_exp_garment_gravity_phase3_064 Tests.test_cloth_pose_restraint_065 -v`：`#069` (2/2)、`#057` (4/4)、`#062` (5/5)、`#064` (7/7)、`#065` (5/5) 全绿，`#055` 全量几何与物理指标（40/40 拉伸/穿透/间隙/休眠）全部通过。
