---
id: seated_high_knee_startbasey_pelvis_pitch_fix_108
title: 修复高屈膝骨盆后倾时 evalSeatedSkirtTargetPoint startBaseY 地下塌陷致右膝穿裙
status: completed
priority: high
tags:
- cloth
- xpbd
- seated
- high-knee
- knee-pierce
session: conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865
---

## 背景与触发来源
在 `#107`（相机重力校平 + 坐姿臀底落地）重算 `floor_reading_sit`（「曲膝捧读」）后暴露的坐姿布料边界 Bug（来自会话 `conversation://23d4b8a5-0c1e-4538-940b-f08e9e670865` 实机验收截屏与消融诊断）。旧版 pre-`#107` 动作上 `#105 V2` 全零穿刺；新版 `#107` 将臀部落到地板（`hips.y: 0.2176 → 0.1050 m`）并显现真实坐地骨盆后倾（`pelvisFwdAxis.y: 0.584 → 0.801`、`rawThighBendRad: 2.24 → 2.41 rad (138.1°)`）后，触发了以下潜伏几何缺陷导致右膝盖骨刺穿绿格纹裙前片。

## 精确代码根因
1. **决定性主因 — `web/live_cloth_xpbd.js:6639-6642`（`evalSeatedSkirtTargetPoint` 中 `startBaseY` 地下塌陷）**：
   - `const startBaseY = oy + (pLeft ? pLeft[1] * lxRest : 0.0) + (pFwd ? pFwd[1] * zHinge : 0.0) + (pUp ? pUp[1] * upComp : upComp);`
   - 当臀部已贴地（`oy = 0.105 m`）且骨盆明显后倾（`pFwd[1] = +0.801`）时，后向铰链项 `pFwd[1] * zHinge`（`zHinge = -0.151 m`）额外往下猛扣 `-12.1 cm`，将 `startBaseY` 直接算到地下 `-0.015 m`（比旧版暴跌 `-12.9 cm`）；
   - 前裙摆目标网格因此跌落至右大腿轴心下方 `-8 ~ -13 cm`（比膝顶低 `19 ~ 24 cm >> maxDist 8.3 cm`），下摆被大腿胶囊反向挤到膝盖底面，形成「上半在膝上、下摆翻到膝下」斜切穿出右膝（`xiaoan_full/a_line` `sRKnee=101`，相机可见穿出 `67`）。
2. **次级上限 — `web/live_cloth_xpbd.js` `detectSittingAndLapContext` 中 `thighBendRad` 2.28 rad 硬上限**：
   - `#107` 校平后极高曲膝达到 `2.41 rad (138.1°)`，撞死在 `#105 V2` 的 `2.28 rad` 截断上限。

## 已验证的内存反事实消融铁证
- 仅在 `highKneeW > 0` 分支消除骨盆后倾时 `pFwd[1] * zHinge` 造成的负向地下塌陷 + 放宽 `thighBendRad` 上限至覆盖 `~2.50 rad`，新版 `#107` `floor_reading_sit` 在 **双角色（`xiaoan_full` / `kaelina_curvy`）× 4 件裙装（`a_line`, `pencil`, `pleated_long`, `dress_camisole_mini`）共 48 项过膝袜穿刺指标（`sLT/sRT/sLK/sRK/sLS/sRS`）瞬间全部归零（`0/0/0/0/0/0`）**。

## 实施范围与验收红线
1. 仅限 `web/live_cloth_xpbd.js` 的 `highKneeW > 0` 分支（严禁触碰原有 5 套碰撞/渲染核与 `#080` 肩带物理，`sit_idle` 必须保持 `0.000 mm` 漂移）；
2. 抑制高屈膝骨盆后倾时 `pFwd[1] * zHinge` 负向地下塌陷，并将 `thighBendRad` 上限放宽至 `~2.50 rad`；
3. 同步复查 `kaelina_curvy` 新版动作下 `rHandDriftMm = 17.35 mm` 问题；
4. 扩展 `Tests/test_seated_lap_bridge_hand_clip_105.py` 纳入新版 `#107` `floor_reading_sit` 的 Möller–Trumbore 三角面穿刺零穿出断言，并执行近景浏览器实机截图验收确认右膝与左膝零穿模。

## 新增同源缺陷 B（2026-12-31 Kaelina 侧后视截屏实证 — 后/侧裙摆被倒提露臀）
- **现象**：`kaelina` 穿紫色格纹 A 字裙播放 `floor_reading_sit` 时，从侧后视角看整个后裙摆与侧后摆被严重向上提起，完整暴露出黑色底裤、臀部与大腿后侧。
- **精确行号与根因（`web/live_cloth_xpbd.js:7470-7472`，`evalSeatedSkirtTargetPoint`）**：
  - `seatedFwd` 对 `arcFwd` 加了 `(1.0 - 0.85 * rearKeepBackMask)` 遮罩，但 `seatedY = startBaseY - arcDown + ...` 对 **`-arcDown` 完全没有前后遮罩**；
  - 普通坐姿 `sit_idle` 下 `arcDown >= 0`，`-arcDown` 把后裙向下铺盖臀部；但在 `#105 V2` 高屈膝分支（`highKneeW > 0, phiLap > π/2`）下 `cos(ang) < 0`，`arcDown` 变为**负值**（`-arcDown` 变成 `+12~18 cm` 向上抬升），直接把**本应向下覆盖臀部与坐垫的后裙摆和侧后摆整片掀到了腰臀上方**！
- **协同修复要点**：仅在 `highKneeW > 0` 分支下，将 `arcDown < 0` 的向上抬升量严格门控在前片（`frontAdvanceMask`）覆盖上扬大腿，而后裙/侧后片（`rearKeepBackMask`）维持沿臀部向下自然垂覆至地面/坐面（`seatPlaneY`），与上述 `startBaseY` 防地下塌陷 & `thighBendRad` 上限放宽在同一函数内一次修净，并追加后/侧视露臀遮盖率断言与双角色前后侧三视角浏览器截屏验收。

## 验证结论

### 1. 质量验证（Quality Verification — 双轨实测证据）
- **核心修改范围（严格零触碰禁止区）**：
  - `web/live_cloth_xpbd.js` 仅修改 `detectSittingAndLapContext`、`buildSeatedArcLut`、`evalSeatedSkirtTargetPoint` 与 `_seatedArcLut` 容量（`Float32Array(65 * 10)`），全部严格门控于 `highKneeW > 0.0`；`diff -u` 确认 **0 行触碰** 5 个禁止核心函数（`projectPointOutsideCapsuleFast`、`_projectSinglePointTwoStage`、`_solvePostTensileCoreGuard`、`freezeBlend`、`_embedAndProtectRenderVertices`）、`#080` `LiveStrapXpbdSolver`、`buildGarmentAwareHandIkColliders`、`web/live_gbuffer.js`、`web/player.js`。
  - **两轮闭环修复要点**：
    1. 缺陷 A（前膝穿袜）：高屈膝 `thighBendRad` 上限 `2.28 → 2.50 rad` 覆盖 `#107` 实测 `2.40 rad (138°)`，并在前片 `hkPanelW` 上屏蔽骨盆后倾造成的负向 `pFwd[1] * zHinge` 地下塌陷。
    2. 缺陷 B（正后/侧后裙摆上掀露臀）：在 `buildSeatedArcLut` 增加零分配后片自然垂臀弧 LUT（`phiLapRear = clamp(phi0Raw + 0.42, 0.35, 0.95)`）；Round 2 将高屈膝抬升区间收束至前片大腿半球 `hkPanelW = highKneeW * smoothstep(-0.02, 0.42, cosFront)`，后片衰减 `+lzRel * hangSin`（`1 - 0.86 * hkRearW`），并按 `lxRest * sign(pLeft · seatFwdXZ)` 动态对齐骨盆帧（`rearPelvisAlignW: 0.55 → 0.95`）抵消 `#107` 的 `34°` 骨盆-双膝扭转。
    3. 核查 C：`#107` `floor_reading_sit` 双角色右手偏移 `rHandDriftMm = 0.000 mm`，裙装右手穿模 `0`。
- **自动化回归测试（Single-Run 实测通过）**：
  - `node --check web/live_cloth_xpbd.js` → exit `0`（79/79 导出一致）。
  - `uv run python -m unittest -v Tests.test_seated_lap_bridge_hand_clip_105`（复用 `dev` 沙箱 `test_seated_lap_bridge_hand_clip_105_task_108` 单次结果，新增世界正后方 `Yaw 180°` / 侧摆高度 / 左右后摆对称断言）：**4/4 通过**（`13.125s`）；`sit_idle` 最大顶点偏移 **`0.000000 mm`**。
  - 既有物理与关联回归（一次性合入后实测）：
    - `Tests.test_strapped_garment_1d_xpbd_slip_physics_080`：**8/8 通过**
    - `Tests.test_brief_bottom_noclip_095`：**4/4 通过**
    - `Tests.test_image_to_pose_web_048`：**7/7 通过**
    - `Tests.test_cloth_pose_restraint_065` 物理用例（`test_02..test_05`）：**4/4 通过**（`test_01` 为既有 `#095` UI DOM 祖先节点迁移无关项）
- **实测关键指标（`#107` `floor_reading_sit`，双角色 × 4 款裙装）**：
  - `kaelina_curvy` A 字裙：前膝穿袜 `1 → 0`；正后方 `Yaw 180°` 覆盖率 `81.9% → 95.2%`；后摆高度 `(左后/右后)` 对齐降至 `0.052 / 0.052 m`（原 `0.197 m` → `-14.7 cm`），臀部穿模 `0`。
  - `kaelina_curvy` 百褶长裙：正后方 `Yaw 180°` 覆盖率 `100.0%`，臀部穿模 `52 → 0`。
  - `xiaoan_full` A 字裙：前膝穿袜 `0`、左臂穿模 `14 → 0`、正后方 `Yaw 180°` 覆盖率 `100.0%`、后摆 `0.043 m`、侧摆 `0.192 → 0.141 m`。
- **浏览器实景多角度验收（`http://127.0.0.1:18090/`，`0` console errors）**：
  - Kaelina 正面近景（`final_step_74.png`）：双膝完全包覆无穿袜、双手在裙外。
  - Kaelina 正后方 `Yaw 180°`（`final_step_96.png`）与小安正后方 `Yaw 180°`（`final_step_113.png`）：左右后摆对称自然垂落、左大腿外侧完全包覆，用户已确认验收通过。

### 2. 交付追踪（Delivery Trace）
- 已合并落盘文件：`web/live_cloth_xpbd.js`、`Tests/test_seated_lap_bridge_hand_clip_105.py`（未配置 Git 远端，本地工作区已实时生效）。
- 临时文件与生命周期清理：已删除全部 `_task_108` 草稿及 `.bak_108*` 备份文件，并已清理 `dev` / `merger` 子代理。
