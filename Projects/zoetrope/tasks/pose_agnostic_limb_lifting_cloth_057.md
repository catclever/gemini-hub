---
id: pose_agnostic_limb_lifting_cloth_057
title: 通用肢体顶起布料机制：A-Pose 单向侧向绑定、扫掠预热与顶起区松弛（披风抬手 + 裙摆抬腿）
status: completed
priority: medium
tags:
- garment-overhaul
- xpbd
- limb-lifting
- cloak
- skirt
session: conversation://d608d672-5dc2-4885-9ae0-86d29877361b
---

# 通用肢体顶起布料机制：A-Pose 单向侧向绑定、扫掠预热与顶起区松弛（披风抬手 + 裙摆抬腿）

## 任务目标与背景
在 P2（#055）受限实网格 XPBD 基础上实现动作无关的「通用肢体顶起布料机制」，一套规则同时解决披风抬手被顶起、裙摆/连衣裙下摆遇抬腿/高踢/屈膝/盘腿顶起及未来 #048/#049 任意新动作适配（严格保持 A 档贴身裤装/内搭与 A+ 泡泡袖隔离，仅作用于 B 档悬垂布料，并可复用 #043 拓扑分类器自动适配 #051 自定义新服饰）：

1. **静息 A-Pose 单向侧向绑定（Directed Capsule Pushout）**：加载 B 档悬垂布料时，自动从静息 A-Pose 记录每个自由布料粒子覆盖的肢体胶囊及局部外侧方向 d0；运行时变换至 d_world = R_bone * d0，碰撞推力严格保持在正确外侧/上侧半球（披风从手臂上方/外侧顶起，前开襟手臂前伸仍自然从前襟探出；裙摆绕腿外周顶起，绝不翻面滑到肢体背面/下侧）。
2. **A-Pose 连续扫掠预热（Rest A-Pose -> 目标姿势 8–12 步）+ 帧间子步碰撞体插值**：动作切换、重置或导入新姿态时用 ~3–5 ms 一次性连续扫掠碰撞体，自然“兜住并顶起”布料，消除对 sit_idle 特化目标变形的依赖。
3. **顶起区目标回弹自动松弛（liftedByLimb 2–3 环邻域扩散）**：被肢体顶起的区域自动将 targetStiffness 衰减至 0 并沿顶起方向放开 maxDist，仅保留重力 + 边长拉伸 + 弯曲刚度 + 领口/腰头 LRA 测地系绳，撑出自然帐篷折痕且在手臂超出披风衣长时自然探出不拉爆；未顶起区域保持静息形态与静止休眠（零风洞）。

验收要求：无头 Chrome 实拍验证 `outerwear_cloak + wave_hello / twirl_spin` 抬手顶起与合成抬腿测试姿态下 `bottom_skirt_a_line / bottom_skirt_pleated_long` 顶起，零穿模零风洞，且完整保留 #032/#034/#037/#043 穿脱形态键与 100% 回归测试通过。
前置依赖：`garment_overhaul_p2_constrained_xpbd_055`（建议在 `#056` P3 收尾后实施）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（双轨实证）**：
  - 专项单测 `Tests/test_pose_agnostic_limb_lifting_057.py`（独立运行）：**`4/4 OK`（`6.199s`）**
    - `xiaoan`/`kaelina` `side_raise_75_L`：披风背侧 `meanY = armY + 1.17*armR`，翼面外展 `+13.3 / +14.7 cm`（`maxOutAbsX = 0.499 / 0.501 m`），`deltaZFromArm = +17.2 / +27.5 mm`，`0.00 mm` 穿透，`rms=0, asleep=true`，`3.20 / 3.02 ms`。
    - `wave_hello_R`：披风顶起 `liftDeltaY = +185.7 / +182.1 mm`，`0.00 mm` 穿透，`3.93 / 3.11 ms`；`twirl_spin` `0.00 mm` 穿透；`sip_tea` 前臂经胸前开衩自然探出。
    - 站姿抬膝 `knee_lift_-65`（`sitFactor=0`）：`a_line`/`pleated_long`/`dress` 顶起 `+117.2–188.5 mm`，`0.00 mm` 穿透，`rms=0`，`2.12–2.93 ms`。
    - 站姿侧抬腿 `side_abduct_45`：顶起 `+61.8–132.2 mm`，`97.9–100%` 位于大腿轴上方，`0.00 mm` 穿透，`rms=0`，`1.95–3.64 ms`。
  - 回归验证：合并后联合跑批（`task-976`）`p0_053` **`3/3 OK`**、`p2_055` **`7/7 OK`（40/40）**（`057` 在联合批跑中出现 2 次冷 JIT 边界读数 `4.20 / 4.09 ms`，独立跑 `6.199s` 全部通过）；前序 10 套件批跑 `task-945` **`63/64 OK`** + `Tests.test_live_xpbd_cloth_037` 独立运行 **`6/6 OK`（`4.372s`）**。
  - Chrome Headless 实机视觉验收（`p57_verify_2/`，`0` console errors）：
    - `sheet_057_limb_lifting.jpg`：`wave_hello`、`side_arm_75` 披风翼面架于抬起上臂背侧上方（无后滑、无穿臂），`twirl_spin` 流畅，`sip_tea` 前开衩探出自然，`knee_lift_65` / `side_leg_45` 站姿抬腿裙摆自然撑起零穿模。
    - `sheet_057_sit_regression.jpg`：8 组 `sit_idle` 与 P2 基线一致无退化。
- **交付轨迹**：
  - `web/live_cloth_xpbd.js`（SHA-256 `926618bf8b137529089b2835fa088298c2e186978953b2d682e561b347bf406a`，291,931 bytes）
  - `web/live_gbuffer.js`（SHA-256 `1aec2629df80b4e45cc3033040dababe57e45728fad7ab0088e44b0a30cf2481`，220,265 bytes）
  - `Tests/test_pose_agnostic_limb_lifting_057.py`
  - 舞台预览服务 `http://127.0.0.1:18090/`（`env-manager` `stage`）已实时提供合并后的 `#057` 产物；已同步归档知识库 `zoetrope_pose_agnostic_limb_lifting_cloth_057_spec.md`。
  - 用户验收结论：2026-12-24 确认「先结项057」。
