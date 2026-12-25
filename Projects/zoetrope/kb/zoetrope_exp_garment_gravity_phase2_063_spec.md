---
title: Zoetrope 独立实验规范：Class A+/A 免重烘焊接松弛场、GPU 重力稳态与极端关节防撕裂 (#063)
description: '#063 Exp Phase 2 spec: zero-rebake 3D-welded GPU slack field (location
  14, 0.000mm seam continuity), 6-region pose gravity residuals, Class A+ puff-sleeve
  gravity steady-state (-13.5/-14.5mm T-pose), Crease-Safe Smooth-Min 14-capsule pushout,
  monotonic extreme-pose layer clearance, crotch midline DQS singularity guard, 57/57
  tests & Chrome Sheet E2 QA.'
date: '2026-12-25'
---

# Zoetrope 独立实验规范：Class A+/A 免重烘焊接松弛场、GPU 重力稳态与极端关节防撕裂 (#063)

- **关联任务**：`exp_garment_gravity_phase2_gpu_slack_aplus_063`（已验收结项，承接 `#062` Phase 1，衔接 `#064` Phase 3）
- **核心模块**：`web/live_cloth_gravity_exp.js`、`web/live_gbuffer.js`、`web/live_cloth_xpbd.js`、`web/math3d.js`、`Tests/test_exp_garment_gravity_phase2_063.py`、`Tests/visual_regression_harness.py`

## 1. 免重烘加载期 3D 焊接松弛场（`location 14` `a_drapeParam`）
- `buildWeldedGarmentSlackField` 在 `.glb` 加载期基于 3D 空间焊接（`tol = 1e-5 m`）+ `body_base` 懒建空间哈希腔体距离 + 2–3 轮焊接拓扑拉普拉斯平滑生成 `Float32Array(V * 4)`（`(slackRadiusM, regionId, materialKappa, normalTiltGain)`），通过 `staticVao` 空余属性槽 **`location 14`** 一次性 `STATIC_DRAW` 上传（总属性 `15 <= 16`，零每帧 CPU 顶点循环，跨 UV 缝差异 **`0.000000 mm`**，免重烘兼容内置 29 件及 `#050/#051` 自定义服装）。
- **同向单调分层保距**：贴体紧致区与非垂坠件严格 `0.000 mm`；`inner_top_camisole / tube_top (6.7–7.0 mm) < top_fitted (11.9 mm)`；`top_sailor_blouse` 领翼/领结峰值 `29.2–32.0 mm`（领根 `yNorm >= 0.855` 锁 `0`）；`bottom_trousers` 裤口 `22.0 mm`、`bottom_shorts` 裤口 `12.0 mm`。
- **6 宿主骨姿态重力残差（`evaluatePoseGravityResiduals -> u_gravRes[6]`）**：覆盖 `Spine2 / Hips / LeftArm / RightArm / LeftLeg / RightLeg`，直立 `<= 2°` 死区严格 `0.000 mm` 恒等，幅值上限 `1.35`，`staticVao` 顶点着色器在 14 胶囊外推**之前**施加重力位移与法线微偏。

## 2. Class A+ 泡泡袖重力稳态平衡点（`_stepAplusArmSway`）
- 实验关闭态（默认 `false`）100% 比特恒等 `#055`（平衡点归零）；
- 实验开启态在二阶阻尼弹簧引入稳态重力平衡点 `x_grav = clampLen(c_sag * Δg_arm, 0.018 * scaleH)`，T-pose 水平举臂停稳后自然保持世界 `-Y` 稳态下坠（小安 `-13.47 mm`、公主 `-14.47 mm`）；`top_puff_sleeve` 袖筒 `a_drapeParam` 保持 `0` 避免与弹簧双倍叠加。

## 3. Class A 极端姿态防撕裂/防穿模治理（合入自极端动作专项）
- **Crease-Safe Smooth-Min 14 胶囊平滑外推**：`evaluateJointFoldMetrics -> u_jointFoldMetrics`（站/走/坐严格 `0`，髋屈 `> 110°`、劈叉、深屈膝平滑开启 `-> 1`），`LIVE_GBUFFER_VERT_SRC` 采用无奇异 Lehmer Softmax 加权法线融合替代顺序硬推，消除腹股沟/腘窝对向法线锯齿撕裂（对向对称误差 `> 10 mm -> 0.00000 mm`、碰撞体顺序敏感误差 `> 20 mm -> 0.00000 mm`、外侧皮肤 `0.0000 mm` 穿透）。
- **极端姿态动态层间保距**：`computeLayerDynamicClearanceBias` 随极端折叠角按 `#030` 壳层严格单调微增（`底裤 0.0 < 吊带 2.3 < 短裤 5.2 < 长裤 5.4 < 披风 8.9 mm`），杜绝底裤边缘反穿外裤。
- **裆部中线 DQS 符号一致对齐与近 180° 防坍缩正则化**：`web/math3d.js`（`selectCoherentDominantJoint` + `blendFourBoneDualQuatsInto`）与 `LIVE_GBUFFER_VERT_SRC` 同步采用 `0.02` 同权确定性偏向低骨索引/`Hips` 与 `1.0 - smoothstep(0.08, 0.35, qLen)` 正则化，彻底消除 `180°` 一字马/`135°` 高抬腿裆部中线坍缩与 NaN。

## 4. 验收基线
- 联合单测 **57/57 通过（`39.252s`）**（`#063` 5/5、`#062` 5/5、`#055` 7/7 40/40 指标、`#057` 4/4、`#058` 17/17、`#041` 7/7、`#060` 5/5、`#045` 7/7，零修改既有断言，零 Top-Level `await`，46 exports / 34 冻结 API / Pass 1 `<= 8 samplers`）。
- Chrome 视觉矩阵 `Tests/visual_regression_harness.py --sheets A,B,C,D,E2 --static-pose-rms`：`console_errors = 0`, `failed_requests = 0`；默认态 A–D 零退化（静态坐姿 4/4 `0.0–0.1 ms` 休眠）；Sheet E2 泡泡袖 T-pose 下坠、水手领与阔腿裤口垂坠、双层内搭零透穿及 `165°` 一字马 / `130°` 高抬腿特写目视验收通过。
