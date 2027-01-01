---
id: seated_long_skirt_underbody_pinning_and_drape_113
title: 修复百褶长裙在席地坐与椅坐下的臀下压坐与贴地铺展物理
status: completed
priority: high
tags:
- cloth
- xpbd
- long-skirt
- seated-physics
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 修复百褶长裙在席地坐与椅坐下的臀下压坐与贴地铺展物理

## 任务目标与背景
修复百褶长裙（`isLongSkirt` / `bottom_skirt_pleated_long`）在两种坐姿下的身下坐压与自然铺展物理（严格零破坏短裙/连衣裙在 `sit_idle` 的 `0.000 mm` 零漂移与 5 个禁止碰撞/渲染核心）：

1. **席地坐（`floor_reading_sit` 等 `pelvisUndersideY <= 0.025 m` 的贴地坐姿，`floorSitW` 门控）**：
   - 解除 `detectSittingAndLapContext` 中 `seatPlaneY = Math.max(0.02, ...)` 及 `evalSeatedSkirtTargetPoint` 中 `+0.012 * scaleH` 对贴地坐姿的人为 `2.0~3.2 cm` 悬空抬高，使贴地座面降至真实地面附近（`~0.003-0.005 m`），确保裙摆能真正垫在臀底下方贴地，根治臀底从白蕾丝裙摆下方露出的问题。
   - 为长裙超出大腿长度的后/侧余量（`overKnee = max(0, drop - thighReach)`）提供真实的**臀下压平 + 地面自然铺散（puddle）**几何路径，使后/侧多出的 ~25 cm 长裙顺着臀底铺展到地面与臀侧，不再悬空撑伞或堆成悬浮环，同时保持前片覆过双膝与脚踝、零腿/膝/臀穿模。

2. **椅坐（`sit_idle` 下的 `isLongSkirt`）**：
   - 改善当前长裙后/侧片被紧绷塞成大腿底水平筒状的问题：让臀底与大腿底后片自然压平贴合座面（`seatPlaneY`），同时赋予座面后缘/两侧褶皱更自然的**压坐铺展与椅侧轻垂感**，前片继续顺滑覆过双膝和小腿，零底裤/臀部/大腿/膝盖穿模。

3. **零回归边界**：
   - 短裙与连衣裙（`bottom_skirt_a_line`、`bottom_skirt_pencil`、`dress_camisole_mini`）在 `sit_idle` 保持 `0.000 mm` 零漂移，在 `floor_reading_sit` 保持 `#105/#108` 零穿模与正后方覆盖率不回退；
   - 0 行触碰 `#080` `LiveStrapXpbdSolver`、`web/live_gbuffer.js`、`web/player.js` 及 5 个禁止 XPBD 核心函数（如需核实 `bodySurfaceProxy` 臀底净空，须只做只读诊断并在明确无侵入方案内解决）。
   - 双角色（`xiaoan_full` & `kaelina_curvy`）× 双坐姿（`floor_reading_sit` & `sit_idle`）多角度（侧/背侧/正后/正面近景）实拍验证通过。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification — 双轨实测证据）
- **核心修改范围（严格门控与零触碰禁止区）**：
  - `web/live_cloth_xpbd.js` 仅修改 `detectSittingAndLapContext`、`evalSeatedSkirtTargetPoint`、`_computeMinPlaneY`（全部严格门控于 `isLongSkirt && sitFactor > 0.15`）；`diff -u` 与 `test_01` 字节级校验确认 **0 行触碰** 5 个禁止核心函数（`projectPointOutsideCapsuleFast`、`_projectSinglePointTwoStage`、`_solvePostTensileCoreGuard`、`freezeBlend`、`_embedAndProtectRenderVertices`）、`#080` `LiveStrapXpbdSolver`、`buildGarmentAwareHandIkColliders`、`web/live_gbuffer.js`、`web/player.js`。
  - **两轮闭环修复要点**：
    1. **席地坐（`floor_reading_sit` + `bottom_skirt_pleated_long`）**：新增 `floorSitW` 与贴合真实 DQS 臀底高度的 `floorSeatPlaneY`（`-0.047..-0.048 m`），解除原 `+2.0~+4.3 cm` 的隐形悬空壁，使长裙后/侧余量真正压平在臀底地面并向臀后/外侧自然扇形铺散（puddle）；Round 2 从真实双小腿骨骼计算小腿中线 `shinMidFwdXZ` 与倾角，将前片正交基刚性对齐小腿中线并沿真实小腿前倾斜率自然下垂，彻底根治右小腿正面穿裙。
    2. **椅坐（`sit_idle` + `bottom_skirt_pleated_long`）**：屏蔽后片 `kneeFwdShift` 与前向弧渗漏，在 `seatPlaneY` 上增加等弧长后/侧向坐压平铺（臀后延展 `5–6 cm`），保留臀下平压与零穿模并消除紧勒筒状感。
- **自动化回归测试（Single-Run 实测通过）**：
  - `uv run python -m unittest -v Tests/test_seated_long_skirt_underbody_pinning_113.py Tests/test_seated_lap_bridge_hand_clip_105.py`（复用 `dev` 沙箱单次实测，新增 `Yaw +7°/0°/-22°` 正面小腿与过膝袜零穿模门禁）：**8/8 通过**（`26.801s`）。
    - `floor_reading_sit` 正面 3 机位小腿/过膝袜穿模点：小安 `82–102 → 0/0/0/0`，Kaelina `221–293 → 0/0/0/0`；上小腿穿裙边数 `95–117 → 0/0/0/0`；背面低视角裸臀暴露点：Kaelina `11–52 → 0/0/0/0/0`，小安 `11–37 → 2/0/0/0/0`。
    - 短裙/连衣裙（`a_line`、`pencil`、`dress_camisole_mini`）在 `sit_idle` 与 `floor_reading_sit`，以及长裙在 `idle_breathe`/`walk_casual`/`floor_kneel_lookback` 均严格 **`0.000000 mm`** 零漂移。
  - 既有合入后回归：`Tests.test_brief_bottom_noclip_095` **4/4**、`Tests.test_strapped_garment_1d_xpbd_slip_physics_080` **8/8**、`Tests.test_cloth_pose_restraint_065` 物理 **4/4**、`Tests.test_xpbd_vertical_flutter_069` 中全部 `pleated_long` 坐姿防抖用例全绿（`#037` `rearFootprintMinSlack = 0.0000`）。
- **浏览器多角度实景验收（`http://127.0.0.1:18090/`，`0` console errors）**：
  - 曲膝捧读正面（`final_step_218.png`，`Yaw 7°`）：双角色双膝与双小腿 100% 覆盖无穿出；
  - 曲膝捧读正后方（`final_step_224.png`，`Yaw 178°`）与侧后方（`final_step_149.png`）：后摆严实贴地铺散、零裸臀/底裤外露；
  - 椅坐 `sit_idle`（`final_step_161.png`，`Yaw 124°`）：臀下平整压坐、臀后自然微铺蕾丝边，用户已确认验收结项。

### 2. 交付追踪（Delivery Trace）
- 已合并落盘文件：`web/live_cloth_xpbd.js`、`Tests/test_seated_long_skirt_underbody_pinning_113.py`、`Tests/test_seated_lap_bridge_hand_clip_105.py`。
- 临时文件与生命周期清理：已删除全部 `_task_113` 草稿及 `.bak_113*` 备份文件，并已清理 `dev` / `merger` 子代理。
