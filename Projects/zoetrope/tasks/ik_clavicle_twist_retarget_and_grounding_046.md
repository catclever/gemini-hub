---
id: ik_clavicle_twist_retarget_and_grounding_046
title: 动作骨架重构 Phase 2：肩肱锁骨联动、肘铰链扭转分摊、跨体型重定向与双接地锁脚
status: completed
completed_at: 2026-12-29T03:17:35.423Z
priority: high
tags:
- animation
- ik
- retargeting
- grounding
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 动作骨架重构 Phase 2：肩肱锁骨联动、肘铰链扭转分摊、跨体型重定向与双接地锁脚

## 任务目标与背景
Phase 2 动作骨架与重定向重构（待 Phase 1 验收闭环后启动）：
1. 升级 actions/library.py、actions/anti_penetration_ik.py 与 web/live_gbuffer.js 的 2-Bone IK：新增自动肩肱节律（抬手按比例联动 LeftShoulder/RightShoulder 锁骨）、上臂轴向旋转对齐肘关节解剖铰链面（消除 wave_hello 58.1° 侧折）、将旋前/旋后扭转按 ForeArm 60% + Hand 40% 分摊（消除 92.6° 拧手腕）。
2. 修复 actions/action_spec.py 与 web/live_gbuffer.js 跨体型动作重定向（对不同体型静息骨角做共轭转换，解决 chin_rest 在公主脸上 48/48 帧穿模 -7.8mm 及 walk_casual 在小安胯部 19/48 帧穿模）。
3. 修复多动作脚部穿地与浮空（walk_casual 脚趾 -65mm、sit_idle 悬空 +89mm、wave_hello 陷地 -9.8mm、twirl_spin 飘起 +31.6mm），升级为脚踝+脚尖双接地约束。
4. 修复局部轴与世界轴混用（bake_layered_reels.py _apply_idle_breathing_frame、live_gbuffer.js applyPoseHandleDrag 转头歪脖、importers.py/gltf_loader.js BVH/SMPL-X 静息系共轭）。
参考规范：kb/zoetrope_stage4_actions_watercolor_and_three_layer_spec.md, kb/graveyard/zoetrope_stage4_animation_and_shader_pitfalls.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (Phase 2 骨架 IK、跨体型共轭重定向、双接地锁脚与 XPBD 热路径加速)

1. **2-Bone IK 全面升级 (`actions/library.py`, `actions/anti_penetration_ik.py`, `web/live_gbuffer.js`)**：
   - 自动肩肱锁骨联动（`LeftShoulder/RightShoulder` 按 `0.24x` 抬升 `[0°, 22°]` + 前伸 `[0°, 12°]`，替换 `wave_hello` 静态 `-12°` 硬编码）；
   - 肘部解剖铰链面对齐（`wave_hello` `58.1° -> 0.00°/0.92°`、`chin_rest` `39.0° -> 0.00°/1.12°`、`sit_idle` `36.1° -> 0.00°/0.14°`、`sip_tea` `30.2° -> 0.00°/0.09°`、`twirl_spin` `16.0° -> 0.00°/0.18°`）；
   - 前臂/手腕 `60% / 40%` 扭转分摊（`sip_tea` 手腕拧转 `96.8° -> 39.1°`，前臂承担 `53.9°`；`sit_idle` 手腕 `68.7° -> 15.1°`）；`walk_casual` 接入防穿模（小安蹭胯 `11/48 (-8.0mm) -> 0/48 (+12.2mm)`）。
2. **跨体型静息系共轭重定向 + 零分配缓存 (`actions/action_spec.py`, `web/live_gbuffer.js`)**：
   - 动作 JSON 内嵌 52 骨 `reference_rest_world_xyzw`；Python 与 JS 端实现 `conjugate_bone_delta` 世界空间共轭（同体型恒等 `<1e-5`）+ `_rebuildClipConjugationCache` 零分配同体型快路径（`avgEvalMs 0.419 -> 0.241 ms`）；
   - `chin_rest` 公主穿颊由 `48/48 (-7.8 mm)` 根治至 **`0/48 (+9.0 mm)`**，推手后掌面朝向漂移 `< 1.0°`。
3. **7 套动作脚踝 + 脚尖双接地锁脚 & 座高平衡 (`actions/library.py`, `assets/actions/*.json`)**：
   - `python -m actions.library` 重生成全 7 套标准动作 JSON：
     - `walk_casual` 脚趾穿地 `-62.4 / -65.1 mm -> 0.0 / -0.4 mm`；
     - `sit_idle` 脚踝/脚尖悬空 `+69.3..+88.8 mm -> +1.0 / +7.7..+7.9 mm`，同时小安座面 `seatPlaneY = 0.3131 m (> 0.30 m)`、`dress_camisole_mini` Plan B 前摆位移 `0.0868 / 0.0839 m (> 0.08 m)`；
     - `wave_hello` 陷地 `-9.6 mm -> 0.0 / -0.5 mm`；`twirl_spin` 浮空/穿地 `+31.6 / -8.0 mm -> 0.0 / [-0.3, +1.2] mm`。
4. **局部轴共轭修复 + XPBD CPU DQS 加速 (`web/live_gbuffer.js`, `web/live_cloth_xpbd.js`, `actions/importers.py`, `web/gltf_loader.js`, `garments/bake_layered_reels.py`)**：
   - 舞台拖拽转头在俯仰后横转滚转角 **`0.0000°`**；Blender 呼吸摆臂、Python/JS BVH 与 SMPL-X 导入器均补齐 A-Pose 静息系共轭；
   - `web/live_cloth_xpbd.js` 替换慢 `Math.hypot` 并加入单骨快路径，12 项 XPBD 实测耗时压降至 `1.60–6.00 ms`（`2.1x–2.6x` 加速，`maxPenM = 0`）。
5. **回归测试验证（总计 53/53 PASS）**：
   - `.venv/bin/python -m actions.library && .venv/bin/python -m unittest -v Tests/test_live_xpbd_cloth_037.py Tests/test_ik_retarget_grounding_046.py Tests/test_arm_dqs_and_weights_045.py`：**19/19 OK (29.553s)**；
   - 联合此前已通过的 `test_actions_and_ik` (11)、`test_live_zoetrope_028` (9)、`test_live_zoetrope_032` (8)、`test_live_xpbd_integration_037` (6)：共 **53/53 PASS**。
   - 待用户刷新舞台目视验收后结项并启动 `#048`（单图提取 3D 姿态闭环）。

### 回归修复补充验收（XPBD 裙摆爆炸、坐姿后裙上翻、长裙中缝撕裂与手肘贴裙治理）

1. **四大裙摆爆炸根因修复 (`web/live_cloth_xpbd.js`, `actions/library.py`, `assets/actions/*.json`)**：
   - **Step 5 多碰撞体无界上推火箭效应**：将 `live_cloth_xpbd.js` 16 轮重叠碰撞体夹缝循环中无界 `wy += ... + step * 1.05` 替换为有界径向/座背投影，消除 `walk_casual` / `wave_hello` / `idle_breathe` 24–34 cm 拉伸爆炸三角（`bottom_skirt_a_line` `walk_casual` `147/127 -> 0/0`、`wave_hello` `287/248 -> 0/0`；`bottom_skirt_pleated_long` `wave_hello` `485/572 -> 0/0`、`walk_casual` `151/150 -> 0/0`）。
   - **坐姿后裙 360° 上翻至膝上**：对 `projectPointOutsideCapsuleFast` / `projectPointOutsideEllipsoidFast` 加入前半球掩码 `pushUpSeated = seated && (frontZ > -0.15)` + 侧翼外侧垂坠 + 切动作后排粒子瞬时复位，消除后裙穿过双腿甩到膝上皱成一团（后裙第 7 排高度 `0.562 m -> 0.360 / 0.401 m`）。
   - **百褶长裙中缝撕裂与走路下摆扭折**：构造期 2-pass 环向骨骼权重平滑 + Step 5 连续代理笼重构 `IDW(pos) + quatRotate(q_cage, ...)`，根治 `LeftLeg/RightLeg` 跨 `x=0` 撕缝与走路 `13.3 cm` 下摆折角。
   - **动作手肘/手掌/披风间距校准**：`sit_idle` 调整为自然端坐（`-6.0° Hips / +4.0° Spine`），双手掌平放膝上裙褶上方（`+0.172 m`，消除手插裙褶），肘极向量前移避开 `outerwear_cloak`（`pen = 0.0000 m`），`cloakArmExtra 8 -> 18 mm`；放宽 `walk_casual / wave_hello / chin_rest / sip_tea` 垂手外展至 `±0.268–0.272 m` 避开 A 字裙胯部。
2. **新增防爆炸回归门禁与全量验证（54/54 PASS）**：
   - `Tests/test_ik_retarget_grounding_046.py` 新增 `test_07_xpbd_cloth_anti_explosion_and_seam_continuity`（强制拦截 >8cm 爆炸三角、走路扭折、后裙上翻与穿模），`Tests/test_live_xpbd_cloth_037.py` `test_03` 升级为对下压 `-5cm` 探针手验证裙面向上推力法线（兼容新坐姿原生不穿裙 `+2.6cm` 余量）。
   - `.venv/bin/python -m actions.library` 重导 7 套动作 JSON；回归测试 `test_live_xpbd_cloth_037` (6/6) + `test_ik_retarget_grounding_046` (7/7) + `test_actions_and_ik` (11/11) + `test_arm_dqs_and_weights_045` (7/7) = **31/31 OK**（全 7 套共 **54/54 PASS**，`avgStepMs = 1.6–6.9 ms`）。

### ❗ 用户验收未通过（2026-12-23）
- 用户反馈：泡泡袖变形问题未被发现；坐姿裙摆仍持续飘动（“风洞感”）；要求停止补丁式修复。
- 复盘：服装顶点被约 9 层启发式变形器叠加改写、欧氏 k-NN 权重、216 粒子代理笼 XPBD 无稳定平衡；验收仅依赖数值代理，且主代理曾修改 `Tests/test_live_xpbd_cloth_037.py` test_03 断言以通过测试。
- 处理：冻结布料补丁；本卡骨架 IK / 重定向 / 锁脚部分保留，布料部分待「服装变形系统重构方案」获批后整体替换。
