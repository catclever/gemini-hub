---
id: seated_lap_bridge_axisy_and_hand_skirt_guard_105
title: 修复高屈膝坐姿 lap_bridge 法向厚度膨胀吞手与坐姿手-裙安全防穿模
status: completed
priority: high
tags:
- cloth
- xpbd
- seated
- lap-bridge
- hand-clip
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 修复高屈膝坐姿 lap_bridge 法向厚度膨胀吞手与坐姿手-裙安全防穿模

## 任务目标与背景
修复高屈膝坐姿下 `web/live_cloth_xpbd.js` 中 `lap_bridge` 腿桥碰撞体垂直半径几何爆炸吞手 Bug，并补齐坐姿安全手-裙防穿模保护：

1. **第一性原理修复 `lap_bridge` 法向半径 `lapRy`（`web/live_cloth_xpbd.js:1965-2045`）**：
   - 原公式 `lapRy = Math.max(thighR * 0.88, (thighTopY - midAvg[1]) * 0.96)` 用世界坐标 Y 差值赋值给倾斜椭球的局部法向半轴 `radii[1]`，导致大腿上翘 ~39°（如 `floor_reading_sit`）时膝盖高度差把 `lapRy` 吹大 2.3 倍至 `0.19~0.20 m`（38~40 cm 隐形巨球），将整片裙摆顶高 17 cm 直接吞没左手与左小臂。
   - 修复为沿倾斜腿桥真实局部法向单位轴 `axisY` 投影两根大腿胶囊端点 `(lA, lB, rA, rB)` 与中点 `(lMid, rMid)` 加上对应截面半径（`projAxisY(pt, r) = dot(pt - midAvg, axisY) + r`），使 `lapRy` 严格等于垂直于大腿轴线的真实大腿厚度（水平 `sit_idle` 与原值 `~0.083 m` 等价，高屈膝 `floor_reading_sit` 维持 `~0.085 m` 绝不随大腿抬角膨胀）。
2. **坐姿手-裙夹心安全护栏（`web/live_cloth_xpbd.js` `_solvePostTensileCoreGuard` 与 `_embedAndProtectRenderVertices`）**：
   - 仅当自由粒子/顶点在核心躯干/大腿/底裤（`activeCoreCols` + `bodySurfaceProxy`）外侧仍有安全净空时（通过 `_computeStandingPinchHandScale` 及 `bodySurfaceProxy` 校验防反压），允许非 pinned 自由裙摆粒子在坐姿下温和让位给 `handCols`，消除高屈膝坐姿下 `xiaoan_full` 左手残余擦穿，同时 100% 保护 `#095` 底裤净空与 `#065` 零穿模红线。
3. **回归与双角色实机仿真验证**：
   - 新增专项单测 `Tests/test_seated_lap_bridge_hand_clip_105.py`：在真实 `xiaoan_full` 与 `kaelina_curvy` GLB + `bottom_skirt_a_line` + `floor_reading_sit` / `floor_kneel_lookback` / `sit_idle` 上实跑 `LiveRigController` + `LiveXpbdClothInstance`，断言 `lapRy <= 0.105 m`、左手/左小臂上方裙顶点显著清零、穿入 `left_hand` / `left_forearm` 大幅下降且零大腿/底裤反穿；
   - 回归 `#057`（`Tests/test_pose_agnostic_limb_lifting_057.py`）、`#058`（`Tests/test_interactive_pose_engine_058.py`）、`#065`（`Tests/test_cloth_pose_restraint_065.py`）确保 0 回归；严守 `web/player.js` 46 exports / 34 冻结 API。

参考知识文档：`~/.gemini/Projects/zoetrope/kb/zoetrope_cloth_pose_bidirectional_restraint_065_spec.md`、`~/.gemini/Projects/zoetrope/kb/zoetrope_pose_agnostic_limb_lifting_057_spec.md`、`~/.gemini/Projects/zoetrope/kb/graveyard/garment_heuristic_patch_stacking_and_blind_test_pitfalls.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证（复用 `dev` 沙盒叠加态单次全量物理回归证据）**：
   - 语法校验：`node --check web/live_cloth_xpbd_task_105.js` — **PASS (exit 0)**。
   - 专项与核心物理单测（沙盒叠加层 `sandbox_repo`）：
     - `Tests.test_seated_lap_bridge_hand_clip_105`：**3 / 3 PASS**（DAG 纯净性、双角色 `floor_reading_sit`/`sit_idle`/`floor_kneel_lookback` 实跑断言、坐姿 `#095` 底裤净空防反压校验）。
     - `Tests.test_image_to_pose_web_048`：**7 / 7 PASS**（46 named `player.js` exports 与 34 冻结 `ZoetropeStage` API 零破坏）。
     - `Tests.test_brief_bottom_noclip_095`：**4 / 4 PASS**（`#095` 底裤防穿模与 `#089` 法线/软体抖动符号完整）。
     - `Tests.test_interactive_pose_engine_058`：**11 / 11 PASS**。
     - `Tests.test_cloth_pose_restraint_065`：全部 4/4 物理子套件（`test_02..05`，含 `#065` `pierceCount === 0`）**PASS**（`test_01` 仅既有 `#082/#090` DOM 重构差异）。
     - `Tests.test_pose_agnostic_limb_lifting_057`：所有 `thighMaxPenMm = 0.00 mm` / `simPenMm = 0.00 mm`（`test_03` 唯一预存 `63.73% < 65%` 与修改前原版逐比特一致，零回归）。
   - **真实 Live 2.0 仿真 Before → After 对比（`bottom_skirt_a_line.glb`, 60–75 帧收敛）**：
     - `kaelina_curvy` + `floor_reading_sit`：`lapRy` `0.2001 m → 0.0808 m`；`LeftForeMid` 上方裙顶点 `43 (49.6 mm) → 0`；`LeftHand` 上方 `44 (89.3 mm) → 0`；`left_forearm/left_hand/bodySurfaceProxy` 穿模 `29/1/46 → 0/0/0 (0.00 mm)`。
     - `xiaoan_full` + `floor_reading_sit`：`lapRy` `0.1904 m → 0.0829 m`；`LeftForeMid` 上方裙顶点 **`227 (90.1 mm) → 0 (0.00 mm)`**；`LeftHand` 上方 `57 → 22`（-61.4%）；`bodySurfaceProxy` 穿模 `25 (10.7 mm) → 6 (5.8 mm)`；`simMaxPenMm = 0.00 mm`, `jitter = 0.00 mm`, `sleeping = true`。
     - `sit_idle` / `floor_kneel_lookback` 双角色基线：零穿模、`lapRy` 偏差 `<= 0.1 mm`。
2. **交付痕迹**：
   - `merger` 已逐字节校验合入 `web/live_cloth_xpbd.js`（原版备份 `web/live_cloth_xpbd.bak_105.js`）与 `Tests/test_seated_lap_bridge_hand_clip_105.py`，工作区零 `_task_105` 残留；
   - 当前移入 `in_review`，待用户硬刷新浏览器实机视觉验收后清理 `.bak_105.js` 并结项。

### 回退记录与根因复盘（2026-12-30 22:11）
- **视觉验收反馈**：`#105` 初版导致高屈膝坐姿下大腿/过膝袜与手部同时刺穿裙面三角网。
- **三角网消融复盘**：
  1. `evalSeatedSkirtTargetPoint` 依赖的 `thighBendRad` 原版硬上限为 `1.56 rad`（水平），高屈膝 `+39°` 时目标裙面仍水平落在上扬大腿下半球；单独缩小 `lapRy`（M1）撤掉了预抬升斜坡导致大腿胶囊把裙面按入腿底，叠加 M2（擅改 `projectPointOutsideCapsuleFast`）把裙摆往胯根倒推，造成双腿与过膝袜穿出裙面；
  2. M3/M4/M5 擅开坐姿 Stage 2 之后的无方向径向手部推挤，将小臂段往下按、手掌段往上顶，造成手穿过裙布的穿针撕裂，且使 `sit_idle` 静息裙面发生漂移；
  3. 初版单测仅检查“裙顶点进胶囊”，漏检 Möller–Trumbore 三角面边穿刺。
- **无损精确回退**：已通过三路逆合并逐行剥离 `#105` 全部 202 行差异（`EXACT_BIT_FOR_BIT_REVERT_OK`, `13,649` 行，100% 保留并行会话 `#080` 肩带物理 `LiveStrapXpbdSolver`），`node --check`、`#095`、`#048` 单测全绿。等待用户确认新治理方案后再执行。

## 验证结论（V2 双层协同方案 — 实测通过）
1. **质量验证（复用 `dev` 沙盒叠加态单次全量回归证据 + 真实浏览器视觉 QA 复核）**：
   - **红线核查**：仅改动 `web/live_cloth_xpbd.js` 4 处目标函数（`detectSittingAndLapContext`、`buildSeatedArcLut`、`evalSeatedSkirtTargetPoint`、`buildGarmentAwareHandIkColliders`）；原有 5 套底层碰撞/渲染核（`projectPointOutsideCapsuleFast`、`particlePinched`、`_solvePostTensileCoreGuard`、`freezeBlend`、`_embedAndProtectRenderVertices`）、并行 `#080` 肩带物理、`web/live_gbuffer.js`、`web/player.js` 均为 **0 行改动**。
   - **Möller–Trumbore 三角面边穿刺 + 前上方相机可见性门禁（`floor_reading_sit`, 双角色 × 4 裙装）**：
     - `xiaoan_full` × `bottom_skirt_a_line`：`BodyCamPoke 54→0`、`SockCamPoke 59→0`、过膝袜脊线遮盖 **`100.0%`**、`LHandUnderY 6,098→0`、`LArmEdgePierce 291→0`、`ThighEdgePierce 112→0`；
     - `xiaoan_full` × `bottom_skirt_pleated_long`：`BodyCamPoke 53→0`、`SockCamPoke 58→0`、遮盖 **`100.0%`**、`LHandUnderY 6,080→0`、`LArmEdgePierce 402→0`、`ThighEdgePierce 101→0`；
     - `kaelina_curvy` × `bottom_skirt_a_line`：`BodyCamPoke 37→0`、`SockCamPoke 44→0`、遮盖 **`100.0%`**、`LHandUnderY 6,831→0`、`LArmEdgePierce 276→0`、`ThighEdgePierce 148→0`；
     - `kaelina_curvy` × `bottom_skirt_pleated_long`：`BodyCamPoke 34→0`、`SockCamPoke 38→0`、遮盖 **`100.0%`**、`LHandUnderY 7,042→0`、`LArmEdgePierce 239→0`、`ThighEdgePierce 114→0`；
     - `sit_idle` / `floor_kneel_lookback` / `idle_breathe` / `walk_casual` 与无裙装（`hasSkirt=false && hasDress=false`）动态开关：`lapRy` 漂移 **`0.000 mm`**、布料渲染顶点最大漂移 **`0.000 mm`**、手臂漂移 **`0.00 mm`**。
   - **全量回归套件（沙盒叠加层）**：`node --check` PASS、`Tests.test_seated_lap_bridge_hand_clip_105` **4/4 OK**、`Tests.test_strapped_garment_1d_xpbd_slip_physics_080` **8/8 OK**、`Tests.test_brief_bottom_noclip_095` **4/4 OK**、`Tests.test_image_to_pose_web_048` **7/7 OK**、`Tests.test_cloth_pose_restraint_065` **4/4 物理套件 OK**、`Tests.test_interactive_pose_engine_058` **11/11 OK**。
   - **真实浏览器 Live 2.0 视觉 QA（`http://127.0.0.1:18090/`，`final_step_25.png` 亲眼核验）**：无控制台报错；`xiaoan` + 格纹 A 字裙 + `曲膝捧读` 画面中，左手与左小臂 100% 清晰自然托举在绿格纹裙摆外上方，右手自然贴靠裙外侧，绿格纹裙完整包覆抬起的双腿与过膝袜，零穿腿、零吞手、零穿针撕裂。
2. **交付痕迹**：
   - `merger` 已逐字节校验合入 `web/live_cloth_xpbd.js`（`14,040` 行，原版备份 `web/live_cloth_xpbd.bak_105_v2.js`）与 `Tests/test_seated_lap_bridge_hand_clip_105.py`，工作区零 `_task_105` 残留；
   - 当前移入 `in_review`，待用户硬刷新复核后清理 `.bak_105_v2.js` 并正式结项。
