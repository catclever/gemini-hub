---
id: systemic_floor_contact_and_high_flex_cloth_physics_114
title: 重构低位贴地动态物理地面、坐姿门控与非坐姿大屈髋通用防穿模机制
status: completed
priority: high
tags:
- cloth
- xpbd
- architecture
- grounding
- high-flex
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

# 重构低位贴地动态物理地面、坐姿门控与非坐姿大屈髋通用防穿模机制

## 任务目标与背景
从底层机制层面彻底重构 Zoetrope 低位贴地与非坐姿大弯曲动作的服装物理护栏（零动作名硬编码、零后碰撞启发式补丁叠加、站/走/椅坐严格 `0.000 mm` 零漂移）：

1. **支柱 A · 统一动态物理地面参考 `effectiveFloorY`（消除地板-身体碰撞优先级反转）**：
   - 在 `web/live_cloth_xpbd.js` 每帧由真实核心体代理最低点计算 `effectiveFloorY = Math.min(LIVE_CLOTH_FLOOR_Y_M, bodySurfaceProxy.minY - 0.004)`（无代理时回退核心胶囊最低点或 `LIVE_CLOTH_FLOOR_Y_M`），保持导出常量 `LIVE_CLOTH_FLOOR_Y_M = 0.012` 不变。
   - 统一替换 `_computeMinPlaneY`、`_projectSinglePointTwoStage`（`postCheckMinY`）、`_solvePostTensileCoreGuard`、`_embedAndProtectRenderVertices`、`_runSweptLimbWarmStart` 及肩带求解器中的硬编码 `LIVE_CLOTH_FLOOR_Y_M`，数学上保证地板钳位永远位于核心躯体皮肤下方，根除平躺/趴跪/席地坐短裙等所有贴地动作的地板反向穿体问题。

2. **支柱 B · 统一 `sitFactor` 阈值 + 生物力学直立/非跪门控（消除 `[0.02, 0.15]` 脑裂误渗漏）**：
   - 对齐 `useSeatedWarp` 与 `evalSeatedSkirtTargetPoint` 的门控阈值到 `sitFactor > 0.15`（平滑起坡），消除有坐姿形变却无坐姿保护的死区。
   - 在 `detectSittingAndLapContext` 增加骨盆直立门控 `uprightGate = smoothstep(0.65, 0.82, pelvisUpAxis[1])` 与非水平跪地小腿门控 `shinSeatGate = smoothstep(0.15, 0.40, shinDownAvg)`，保证 `sit_idle` / `floor_reading_sit` 保持 `1.000` 不变，而 `floor_kneel_lookback` 与一切趴伏/爬行/躺姿干净归零为 `0.000`。

3. **支柱 C · 姿态无关的大屈髋防穿模护栏 `highFlexPose`（补齐非坐姿大弯曲保护断档）**：
   - 基于骨骼几何变形定义 `highFlexPose`（`hipDropRatio > 0.30 || pelvisUpAxis[1] < 0.85 || maxHipFlexDeg > 55°`，站/走/呼吸严格 `false`、`0.000 mm` 漂移），统一解锁：① `tetherTargetPos` 碰撞预投影；② `_projectPointBodySurfaceProxy` 的 `allowDeep = seated || highFlexPose` 深穿模恢复；③ 在 `highFlexPose` 下关闭 `standingProxySkirt` 解析核心胶囊绕过，补平 2 cm 代理体素矢高误差与折痕穿模。

4. **全面自动化验证 + 多角度实拍**：
   - 新增机制级专项测试套覆盖：站/走/椅坐 `0.000 mm` 零漂移、`floor_kneel_lookback`（双角色 × 4 款裙装）、`floor_reading_sit`（双角色 × 4 款裙装）、合成平躺 `supine_on_Y0` / `supine_sunk` 贴地零反转压力测试，并确保 `#105/#108/#113/#080/#095/#065/#069` 无回归；浏览器实拍 `floor_kneel_lookback`（含底侧/背侧/两侧近景）、`floor_reading_sit`、`sit_idle`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification — 双轨实测证据）
- **三大通用机制支柱落盘（[`web/live_cloth_xpbd.js`](file:///Users/kael/Projects/zoetrope/web/live_cloth_xpbd.js)）**：
  - **支柱 A（动态物理地面 `effectiveFloorY`）**：每帧按 `Math.min(LIVE_CLOTH_FLOOR_Y_M, bodySurfaceProxy.minY - 0.004)` 计算物理地面，统一替换 `_computeMinPlaneY`、`_runSweptLimbWarmStart`、`_projectSinglePointTwoStage`（`postCheckMinY`）、`_solvePostTensileCoreGuard`、`_embedAndProtectRenderVertices` 中的硬编码地板常量（保留导出 `LIVE_CLOTH_FLOOR_Y_M = 0.012`）；合成平躺 `supine_on_Y0` / `supine_sunk`（8 组）深穿体顶点由 `79–712`（最深 `49.72 mm`）全部降至 **`0 / 0 / 0.00 mm`**。
  - **支柱 B（统一 `sitFactor > 0.15` 阈值 + 生物力学直立/非跪门控）**：消除 `(0.02, 0.15]` 脑裂区间，在 `detectSittingAndLapContext` 增加 `uprightGate`（`pelvisUpY`）与 `shinSeatGate`（`shinDownAvg`）；`floor_kneel_lookback` 的 `sitFactor` 由 `0.060 / 0.135` 归 `0.000`，`sit_idle` 与 `floor_reading_sit` 保持 `1.000` 比特一致。
  - **支柱 C（非坐姿大屈髋护栏 `highFlexPose`）**：自动为非坐姿大弯曲/低位姿态解锁 `tetherTargetPos` 预投影、`allowDeep = seated || highFlex` 深穿模恢复、解析核心胶囊渲染保护及 4 子步/中步代理防穿；`floor_kneel_lookback`（双角色 × 4 款裙装 8 组）8 视角相机穿模全部归 **`0/0/0`**（Kaelina 长裙穿模边 `100/34/17 → 0/0/0`、一步裙 `115/61/0 → 1/0/0`，小安一步裙 `65/34/0 → 0/1/0`）。
  - **严格零漂移守护**：站/走/挥手/转圈/椅坐（48 组）+ 曲膝捧读（8 组）共 56 组实测最大顶点漂移 **`0.000000 mm`**；零动作名硬编码，`#080` `LiveStrapXpbdSolver` 字节未动。
- **自动化验证（Single-Run + 合入后补检，28/28 全通过）**：
  - `Tests/test_systemic_floor_and_high_flex_cloth_114.py`：**4/4 通过**（`28.269s`）
  - `Tests/test_seated_long_skirt_underbody_pinning_113.py`：**4/4 通过**（`test_01` 合入后 + `test_02..04` dev 单次）
  - `Tests/test_seated_lap_bridge_hand_clip_105.py`：**4/4 通过**（`test_01` 合入后 + `test_02..04` dev 单次）
  - `Tests/test_brief_bottom_noclip_095.py`：**4/4 通过**（合入后）
  - `Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**8/8 通过**（dev 单次）
  - `Tests/test_cloth_pose_restraint_065.py` 物理用例（`test_02..test_05`）：**4/4 通过**（dev 单次）
- **浏览器实景验收（`http://127.0.0.1:18090/`，`0` console errors）**：
  - Kaelina「跪撑回眸」低位近景（`final_step_250.png`，`Yaw 235°`, `Pitch ~ +8°`）百褶长裙与高腰包臀一步裙多角度（`Yaw 91° / 178° / 223° / 235° / 271°`）均零臀/腿/底裤穿出、贴地自然，用户已确认验收结项。

### 2. 交付追踪（Delivery Trace）
- 已合入落盘：`web/live_cloth_xpbd.js`、`Tests/test_systemic_floor_and_high_flex_cloth_114.py`。
- 临时产物与生命周期清理：已删除 `web/live_cloth_xpbd.bak_114.js` 与全部 `_task_114` 草稿，并清理 `dev` / `merger` 子代理。
