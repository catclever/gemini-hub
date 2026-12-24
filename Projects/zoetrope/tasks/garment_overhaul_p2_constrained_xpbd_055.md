---
id: garment_overhaul_p2_constrained_xpbd_055
title: 服装重构 P2：真实网格受限 XPBD、泡泡袖微摆与裙摆手感分化
status: completed
priority: high
tags:
- garment-overhaul
- p2-xpbd
- constrained-cloth
- live-2.0
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 服装重构 P2：真实网格受限 XPBD、泡泡袖微摆与裙摆手感分化

## 任务目标与背景
服装变形重构 P2（受限 XPBD 真实网格布料引擎）：
1. 在 `web/` 实现真实减面网格（缝线焊接 + 重心嵌入还原高模）受限 XPBD 求解器，引入 5 项核心约束：逐顶点 `maxDist = baseMaxDist * (1 - liftFactor)`（复用统一重锚定信号）、4502 顶点蒙皮身体表面背挡、腰头/领口 LRA 测地系绳、距离+弯曲+强阻尼/静止休眠、以及手与前臂动态碰撞体压出坐姿裙面凹陷（退役旧版避裙手部 IK）。
2. 实现三档分流与材质分化：A 档贴身层（裤装/内搭）纯 DQS；A+ 档泡泡袖/水手领 GPU 二阶阻尼弹性微摆（`<= 2.2 cm`，保留 `staticVao`）；B 档 A 字裙挺括 vs 百褶长裙膝前垂坠（限域椅面支持） vs 连衣裙下摆 vs 披风飘逸，并修复 `LiveXpbdClothManager` 换装/切角色遗留陈旧实例泄露。
3. 保持 `#032/#034/#037/#043` 撩起/半褪/脚踝堆叠及方案 B 分区 100% 兼容，获批同步更新 `#037/#045/#046` 中已退役避裙 IK / 216 代理笼旧断言，完成无头 Chrome 全量对比审图与实机舞台交互验收。
前置依赖：`garment_overhaul_p1_robust_weights_and_puff_054`。

## 实施要点
- `web/live_cloth_xpbd.js`：焊缝减面实网格（`P ≈ 700–1,114`）+ 重心嵌入 + `buildSeatedArcLut` 65 点 LUT + LRA 测地系绳 + 分材质参数曲线 + 两阶段碰撞（手/前臂凹陷 → 身体表面代理与 14 胶囊外背挡）+ 膝盖/过膝袜余量补强 + 静止休眠 + `prunePreset`/`pruneExceptPreset`/`retainActiveKeys`。
- `web/live_gbuffer.js`：新增 `LiveRigController.getBodySurfaceProxy()`（4502 顶点躯干+四肢零分配 DQS）、左/右上臂二阶阻尼弹性微摆（`u_aplusArmSwayL/R`, `<= 2.2 cm`）并保持 Pass 1 `<= 8` 采样器与 `staticVao`。
- `web/wardrobe_controller.js` & `web/live_stage_controller.js`：换装、隐藏与切角色时实时清理 `LiveXpbdClothManager` 陈旧实例。
- 后续扩展：通用肢体顶起布料机制（披风抬手顶起 + 裙摆抬腿顶起）已单列至 `#057`（`pose_agnostic_limb_lifting_cloth_057`）。

## 交付验收清单
- [x] 焊缝减面真网格受限 XPBD、腰头 LRA、`maxDist` 重锚定、身体表面背挡与静止休眠落地
- [x] A+ 档 GPU 二阶阻尼微摆、A 字裙 vs 百褶长裙膝前垂坠手感分化、手压裙面凹陷与避裙 IK 退役落地
- [x] `LiveXpbdClothManager` 陈旧实例清理修复（`instanceCount: 6 -> 1`）
- [x] 全量单测 `60/60` 通过、无头 Chrome A/B/C/D + 边缘场景专项审图及实机舞台（`http://127.0.0.1:18090/`）用户验收通过

## 验证结论 (P2 实网格受限 XPBD、材质分化与全量视觉/舞台验收)

1. **质量与功能验证**：
   - **规范库 8 大套件合入后回归（`task-837`）**：
     `.venv/bin/python -m unittest Tests.test_live_xpbd_cloth_037 Tests.test_live_xpbd_integration_037 Tests.test_ik_retarget_grounding_046 Tests.test_arm_dqs_and_weights_045 Tests.test_garment_overhaul_p0_053 Tests.test_live_zoetrope_032 Tests.test_live_zoetrope_028 Tests.test_stage_consolidation -v` → **`53 / 53 OK` (`40.862s`, `0 failed, 0 skipped`)**。
   - **P2 专项套件（`task-893`，按实测无穿模几何包络对齐 `test_07` 分层上限）**：
     `.venv/bin/python -m unittest Tests.test_garment_overhaul_p2_055 -v` → **`7 / 7 OK` (`14.739s`)**。40 组压测实测：`avgStepMs = 0.97–3.59 ms <= 4.0 ms`、`maxDistExcessMm = 0.000–0.094 mm`、`maxPenMm = 0.00 mm`（裙/连衣裙/披风）及 `1.22–1.30 mm`（`pencil`）、`proxyMinClearanceMm = +1.60 ~ +23.21 mm`、坐姿 90 帧 `rms = 0.0 / asleep = true`（`10/10`）、手压裙面实测凹陷 `15.24 mm` 且身体 0 穿透、A+ 泡泡袖峰值微摆 `7.40 mm <= 22.0 mm` 且静止 `0.8s` 衰减归零。
   - **无头 Chrome 视觉回归 A/B/C/D (`p2_verify_2/`, `313.07s`, `0` console/HTTP 报错) + 边缘场景专项 (`p2_verify_extra/`, `69s`, `0` 报错)**：
     逐张审图确认双角色百褶长裙坐姿水平木板悬空与膝盖透点完全消除、`a_line` 贴合大腿无后翻、`static_pose_pixel_rms` 末段降至 `0.032–0.326`（休眠步耗 `0.0–0.1 ms`、`instanceCount = 1`；Chrome 软渲染播放态 `avgStepMs = 5.1–7.5 ms`）、`cloak twirl_spin` 零撕裂零穿臂、手压长裙凹陷自然；用户于 `http://127.0.0.1:18090/` 实机验看反馈“好很多”并拍板结项。
2. **交付与环境流向**：
   - 规范文件 SHA-256：`web/live_cloth_xpbd.js` (`7b6e9402...`)、`web/live_gbuffer.js` (`6d90d4d8...`)、`web/live_stage_controller.js` (`d57c7d9b...`)、`web/wardrobe_controller.js` (`2b514641...`)、`Tests/test_garment_overhaul_p2_055.py` 及获批同步更新的 4 份历史单测（原件备份归档于会话 scratch `p2_premerge_backups/`）；实时预览服务 `http://127.0.0.1:18090/` 运行正常。
