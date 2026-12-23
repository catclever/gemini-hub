---
id: garment_overhaul_p0_harness_and_rollback_053
title: '服装重构 P0：画面回归矩阵基线、布料回退 #045 与重锚定目标函数统一'
status: completed
priority: high
tags:
- garment-overhaul
- p0-baseline
- visual-regression
- rollback
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 服装重构 P0：画面回归矩阵基线、布料回退 #045 与重锚定目标函数统一

## 任务目标与背景
服装变形重构 P0（摸底与回退）：
1. 搭建无头 Chrome WebGL2 视觉回归矩阵工具（`Tests/visual_regression_harness.py`），支持 2 角色 × 7 动作 × 核心套装（含 `top_puff_sleeve` / `bottom_skirt_a_line` / `bottom_skirt_pleated_long` / `outerwear_cloak`）× 多视角 + 多时刻速度采样，输出拼图对比表供逐张目视审查。
2. 拍摄当前状态（`#046` 补丁态）完整基线对比图，实证定位泡泡袖畸变与坐姿风洞飘动原因。
3. 按殿下拍板执行「布料部分临时回退至 #045 结束时验收版本」（同时保留 `#046` 骨骼/IK/锁脚与 `#047/#050/#051` 功能），并用无头 Chrome 对比图实测验证回退态安全无爆炸。
4. 将散落三处的宿主骨骼重锚定公式（`web/live_gbuffer.js` GPU/JS 镜像 与 `web/live_cloth_xpbd.js` CPU）收拢为单一共享目标计算函数，补齐 GPU/CPU 一致性单测（零行为变更）。
前置规范：`garment_deformation_overhaul_plan.md` V3。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (P0 摸底：无头 Chrome 视觉回归矩阵、重锚定统一与布料回退 #045)

1. **无头 Chrome WebGL2 画面回归矩阵 (`Tests/visual_regression_harness.py`)**：
   - 纯 Python 标准库 + Pillow + NumPy CDP 客户端（完整 RFC 6455 FIN/分片/Ping-Pong 帧组装），支持 Sheet A（泡泡袖/水手服）、B（裙摆/披风）、C（坐姿动态与静态暂停风洞 RMS）、D（撩起/半褪/褪至脚踝）及 Console/HTTP 零报错校验。
   - **当前基线（回退前 `p0_baseline_before/`）实测取证**：`console_errors=[]`、`failed_requests=[]`；泡泡袖与水手服在 `wave_hello`/`chin_rest` 抬手时肩头脱节鼓起；`sit_idle` 静止第 0 帧下 `static_pose_pixel_rms` 仍达 `3.71–7.29`（播放态 `15.02–20.04`）；`bottom_skirt_pleated_long` 呈水平木板悬空；另发现 `LiveXpbdClothManager` 换装后遗留未清理旧实例（`instanceCount=4..6`）。
2. **统一宿主骨骼重锚定目标函数 (`web/math3d.js`, `web/live_gbuffer.js`, `web/live_cloth_xpbd.js`)**：
   - 提取零分配单一权威实现 `computeHostBoneReanchorWeights`、`packReanchorDualQuats`、`computeReanchoredSkinnedTargetDqsJS` 放入 `web/math3d.js`（保持 `math3d -> live_cloth_xpbd -> live_gbuffer` 无环 DAG 且 `live_cloth_xpbd.js` 零 DOM 依赖），`live_gbuffer.js` 与 `live_cloth_xpbd.js` Step 1/Step 5 统一调用，常量零修改。
   - 新增 `Tests/test_garment_overhaul_p0_053.py` 验证 GPU GLSL vs JS 镜像 vs XPBD Step 1/5 目标一致性误差 `< 3.5e-5 m`（`hem_lift`/`back_hem_lift`/`half_off`/`knee_ankle`/`chest_lift`）。
3. **布料部分回退 `#045` 与对比图核验 (`web/live_cloth_xpbd.js`, `p0_after_rollback/`)**：
   - 将 `live_cloth_xpbd.js` 回退至 `#045` 行为并接入统一重锚定函数（保留 `#046` 骨骼/IK/锁脚及 `#047/#050/#051`）。Chrome 实拍 `p0_after_rollback/` 确认：`0` JS/HTTP 报错；同时实测记录 `#045` 布料配合 `#046` 坐姿时存在后裙上翻与静态 `3.89–7.56` RMS 飘动（将在 P2 受限 XPBD 中彻底根治）。
4. **单次全量回归验证**：
   - `.venv/bin/python -m unittest Tests.test_garment_overhaul_p0_053 Tests.test_live_zoetrope_028 Tests.test_live_zoetrope_032 Tests.test_universal_ankle_fold_043 Tests.test_live_xpbd_cloth_037 Tests.test_arm_dqs_and_weights_045 Tests.test_stage_consolidation -v` → **49/49 OK (7.367s)**。
