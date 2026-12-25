---
title: 'Zoetrope XPBD 布料受压屈曲柔顺度与防 30Hz 垂直闪动规范 (#068 + #069)'
description: '#068+#069 XPBD vertical 30Hz trampoline flutter elimination spec: smooth
  tiltWeight gravityScale ramp & 0.05..0.22 sitGate, dimensionless wSum-proportional
  buckling compliance on err<0 structural/bending edges (replacing rigid 1e-8*6),
  zero-GC 28% Rayleigh constraint velocity damping, universal non-cloak post-collision
  prevPos sync (0.000mm upright ON/OFF identity), C1-continuous directed-limb Case
  2 envelope, reducing vertical flips by 97.9%-100%.'
date: '2026-12-25'
---

# Zoetrope XPBD 布料受压屈曲柔顺度与防 30Hz 垂直闪动规范 (#068 + #069)

## 1. 背景与根因
在 `#064` 世界重力垂坠物理转正默认开启后，裙装在坐姿（`sit_idle`）、半褪（`half_off`）、撩起（`hem_lift`）、微倾站姿（`colab_kaelina_standing`）与行走（`walk_casual`）中暴露出两类 30 Hz 高频闪动：
1. **重力倍率阶跃跳变（#068）**：`web/live_cloth_gravity_exp.js` 中 `evaluateHostPlumbState` 在骨盆倾角越过 `2.0°` 死区时直接给出全额 `gravityScale`（`1.12–1.18`），且 `sitGate` 在 `sitFactor = 0.263` 仍触发单帧脉冲。
2. **受压近刚体反弹（#069，95%+ 垂直 `±Y` 闪动根因）**：`web/live_cloth_xpbd.js` 中 `_solveConstraintSubstep` 的 `structCompliance = 1.5e-9..1.8e-8`，导致 `alpha = cCompliance * invSubDt2 <= 0.001`，即便对受压边（`err < 0`）乘以 `6.0` 也仍远小于 `wSum ≈ 2.0`（99.7%–99.97% 刚体）。褶皱受压时单子步将顶点向上猛推 `+13..29 mm`，未经阻尼直接转化为 `+2..3.5 m/s` 垂直 Verlet 速度，下一子步再被拉伸拽回，形成自激 30 Hz 上下蹦床；同时非激活态后碰撞投影未同步 `prevPos`，且行走 `_applyDirectedLimbPushoutForParticle` Case 2 在 `signedProj < 0` 时无视边界平滑衰减产生 `+60 mm` 单子步垂直瞬移。

## 2. 强制工程规范
- **连续重力倍率与坐姿早退（`web/live_cloth_gravity_exp.js`）**：
  - `outState.gravityScale = 1.0 + (profile.gravityScale - 1.0) * outState.tiltWeight`；
  - `sitGate = 1.0 - smoothstep(0.05, 0.22, sitFactor)`。
- **无量纲受压屈曲柔顺度（`web/live_cloth_xpbd.js` `_solveConstraintSubstep`）**：
  - 绝不可用 `alpha *= 6.0` 期望软化 `1e-8` 量级的受压刚度；非披风裙装受压边（`err < 0`）必须使用与 `wSum` 同量级的无量纲屈曲柔顺度：`struct: Math.max(alpha * 6.0, 4.5 * wSum)`、`bend: Math.max(alpha * 4.0, 12.0 * wSum)`、`halfOff bend: Math.max(alpha * 3.0, 8.0 * wSum)`，同时保持拉伸边（`err > 0`）严格硬挺以保障 `#055`/`#065` 抗拉伸红线。
- **零 GC Rayleigh 约束速度阻尼 + 统一后碰撞 `prevPos` 同步**：
  - 构造期预分配 `this._preConstraintPos` 与 `this.prePostPos`（严禁 `step()` 内逐帧分配）；
  - 每子步将 `28%` 约束位移同步回 `prevPos`；非披风裙装（非纯 morph 冻结态）统一采用 `colPrevSyncAlpha = 0.92..0.98` 与 `postSyncAlpha = 0.45..1.0` 同步后碰撞投影位移回 `prevPos`，保持直立态 `gravExp ON === OFF` 精确 `0.000000 mm` 恒等。
- **Directed-Limb Case 2 C1 连续包络**：
  - 动态子步对非披风裙装乘以 `latGate * envGate * sDeltaGate * sEndGate` 并施加上限 `maxCase2StepM = 0.015 * scaleH`（仅一次性 `_runSweptLimbWarmStart` 保留无上限暖启动），消除行走跨腿垂直瞬移。

## 3. 回归门禁
- 回归套件：[test_xpbd_vertical_flutter_069.py](file:///Users/kael/Projects/zoetrope/Tests/test_xpbd_vertical_flutter_069.py)（验证 `sit_idle`/`half_off`/`hem_lift`/`colab_kaelina_standing`/`idle_breathe`/`walk_casual` 垂直闪动压降 97.9%–100%、穿透 `0.00 mm`、直立恒等 `0.000000 mm`）。
