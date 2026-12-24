---
id: exp_garment_gravity_phase3_halfoff_reanchor_064
title: 实验 Phase 3：半褪动态余量释放、下装全链路重锚定与转正评估
status: backlog
priority: medium
tags:
- experiment
- garment-gravity
- half-off
- reanchor
- live-2.0
session: null
---

# 实验 Phase 3：半褪动态余量释放、下装全链路重锚定与转正评估

## 任务目标与背景
独立实验 Phase 3（承接 Phase 1 `#062`、Phase 2 `#063` 与上游前置底座 `#065`，完成半褪/褪至脚踝有机结合、大动作×半褪防撕裂重构及转正评估）：
1. **上装/内衣/连衣裙/开衫半褪动态松弛释放（`σ_halfoff`）**：按半褪 Morph 位移场（单肩/双肩/`arm_crook`/`strapless_drop`）自动释放动态松弛余量，实现直立零偏差、俯身垂挂悬空、仰卧贴体托举。
2. **下装半褪四段全链路重锚定 + 离地脚踝重力偏垂**：
   - 扩展 `web/math3d.js` 向下重锚定覆盖 `Hips -> UpLeg(mid_thigh) -> Leg -> Foot` 四段连续过渡（填补 `mid_thigh` 大腿中段真空）；
   - 为离地/抬腿态下的 `knee_ankle` 脚踝堆叠褶加入脚踝系 `Δg_pose` 重力偏垂，消除悬空水平呼啦圈感。
3. **【新增合入】解除 `halfOff > 0.02` 对 XPBD 的全局冻结**：
   - 废除 `web/live_cloth_xpbd.js` 中 `halfOffActive` 一刀切关闭 `#057` 肢体顶起、`#062` 重力、扫掠预热并将 `maxDist -> 0` / `pinStrength -> 0.95` 的僵硬锁死；
   - 按形变语义分区：手捏掀角区（`hem_lift` 局部）保持高 Pin，褪下失锚区释放可控柔性 `maxDist` 与实时碰撞/重力/肢体顶起，让褪下衣物在大动作下自然滑移避让而非硬穿或折断。
4. **【新增合入】上装半褪臂骨侧向重锚定**：
   - 针对 `one_shoulder` / `half_off` / `arm_crook`，将滑落至肩臂段的顶点动态混入 `LeftArm / RightArm / ForeArm` 局部宿主矩阵（同时保持肩背锚定于 `Spine2`），根治大幅抬臂/后仰时滑肩布料与手臂脱节穿模。
5. **【新增合入】跨腿重锚定防拉丝与「单腿挂挂（Dominant-Leg Lock）」安全退化通道**：
   - 修复 `web/math3d.js` `computeReanchoredSkinnedTargetDqsJS` 中 `sideT = smoothstep(-0.045, 0.045, bx)` 在双腿大劈叉/高抬腿时横跨 `1 m+` 强行 DQS 桥接拉丝的根因；
   - 衔接 `#065` 可控弹力参数与动作反向约束协议：默认在有限弹力范围内维持“套在双腿上”的构图（并由反向约束硬拉停限位）；当反向约束关闭/用户强制解除且超出弹力上限时，单筒下装（裙装/底裤）平滑退化为**支撑腿单腿挂挂（Dominant-Leg Lock）**让另一条腿自然抽离，双裤管下装（长裤/短裤）严格左右腿骨隔离并对裆桥做超限退让。
6. **Phase 1–3 综合性能与视觉转正评估**：汇总全套性能/单测/Chrome 视觉 A/B 实测证据，由用户拍板决定是否默认转正并沉淀正式 `kb/` 规范。

设计蓝图：`~/.gemini/Projects/zoetrope/design/tentative/2026-12-24_exp_garment_gravity_drape_plan.md`（来源会话 `conversation://2124a5fe-07b6-4aba-8f93-8e28dd71771a`，大动作×半褪合入讨论 `conversation://402a8dcf-1022-4310-a8dc-d77008286e13`）

## 实施要点
- 核心模块：`web/math3d.js`（四段下装重锚定 + 上装臂骨重锚定 + Dominant-Leg Lock 开关接口）、`web/live_cloth_xpbd.js`（解除 `halfOff` 全局冻结 + 失锚区松弛）、`web/live_cloth_gravity_exp.js`、`web/live_gbuffer.js`（GLSL 与 JS 重锚定镜像误差 `< 1e-4 m`）。
- 上游依赖：排在 **`#065`（`cloth_pose_bidirectional_restraint_and_extreme_pose_065`）之后**，直接消费 `#065` 提供的 `PoseClothHints`（`legSplitDeg` / `supportLeg`）、可控弹力参数 `fabricElasticity` 与 `restraintEnabled` / `RestraintPair` 契约。

## 交付验收清单
- [ ] `math3d.js` + `live_gbuffer.js` 四段下装重锚定、上装臂骨重锚定及跨腿防拉丝/单腿挂挂退化通道实现
- [ ] `live_cloth_xpbd.js` 解除 `halfOff` 全局冻结，半褪失锚区松弛 + `#057`/`#062` 协同验证
- [ ] 自动化单测 + 无头 Chrome 视觉矩阵（含半褪×大抬腿/劈叉专项对比审图）与转正评估汇总
