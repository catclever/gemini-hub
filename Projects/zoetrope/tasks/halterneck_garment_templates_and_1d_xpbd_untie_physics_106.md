---
id: halterneck_garment_templates_and_1d_xpbd_untie_physics_106
title: 挂脖装 3D 参数化双模板（上衣+文胸）与后颈解扣 1D XPBD 垂落物理
status: completed
priority: high
tags:
- garment-physics
- xpbd
- halterneck
- 3d-templates
session: conversation://430e3bb8-9b80-45c5-829a-e7ff2a0045e4
---

# 挂脖装 3D 参数化双模板（上衣+文胸）与后颈解扣 1D XPBD 垂落物理

## 任务目标与背景
在 #080 1D 细肩带 XPBD 底座之上，为 Zoetrope 补齐真实参数化 3D 挂脖装（Halterneck）基座与后颈解扣 1D XPBD 垂落物理，分两步交付：

- **Step 1（首款挂脖模板 + 挂脖 1D XPBD 核心引擎）**：
  - 在本地参数化建模管线（`parts/part_spec.py`、`parts/build_parts.py`、`garments/cloth_sim.py`、`garments/export_live_assets.py`、`contracts/build_cel_wardrobe_sheets.py`）产出双角色（`xiaoan_full` + `kaelina_curvy`）首款挂脖露背短上衣 `top_halter`（挂脖带做独立开放管带分量，在后颈正中自然分为左右两段对接，前端紧贴前胸上缘，衣身保留 `state_half_off` / `state_hem_lift_1..5` 目标层形态键）；
  - 扩展 `web/live_cloth_xpbd.js` `LiveStrapXpbdSolver`：新增 `neck_head` 颈部贴肤碰撞胶囊与 **后颈解扣自由末端（`openEnd: invMass[N-1] = 1`）模式**，零新增前端 UI，复用现有 `0%–100%` 滑块实现：`0%–20%` 后颈微松、`20%–65%` 后颈解扣沿颈侧滑向锁骨、`65%–100%` 两条自由系带在胸前自然垂荡 + 前襟/罩杯下褪（全链路零穿颈/零穿胸 + `#069` 防闪动休眠 + `< 0.1 ms`）。
- **Step 2（复用求解器扩展第二款挂脖模板 + 衔接 `#051`）**：
  - 产出双角色第二款挂脖文胸 `underwear_halter_bralette`（直接复用同一套挂脖带 1D XPBD 求解器，支持与 `top_halter` 多层叠穿隔离），并评估/支持将 `#051` AI 生衣「紫蕾丝黄边挂脖文胸」等挂脖变体平滑升级绑定至真·挂脖 3D 模板网格。
- **验收**：双角色专项 Node.js 实模单测 + Chrome WebGL2 视觉拼图逐张目视审查。

*（由 `#080` 实机验收讨论派生，待 `#080` 闪烁修复合入验收后立即启动。）*

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（双轨实测证据，待用户实机终验）

### 1. 质量与功能验证（单测 + Chrome WebGL2 双角色视觉实测）
- **专项实模单测（全部 4 个真实导出挂脖 GLB）**：`.venv/bin/python -m unittest -v Tests/test_halterneck_garment_1d_xpbd_106.py` → **5/5 PASSED (`OK`, 2.599s)**：
  - 纯 ES DAG 纯净度（`web/live_cloth_xpbd.js` 唯一静态 import `["./math3d.js"]`、`web/asset_registry.js` 严格零 import）与 31 件服装 Py↔JS 全链路表对齐（含 `#051` `SLOT_PART_CATALOG` / `SLOT_TEMPLATE_PART_OPTIONS`）；
  - 双角色全部 4 个真实 GLB（`{xiaoan_full,kaelina_curvy}/{top_halter,underwear_halter_bralette}.glb`）纯几何自动提取 `N=28` 均匀挂脖带链（`chainMode === "halter_tie"`、静止误差 `< 0.1 mm`、前胸锚点间隙 `< 6 mm`）；
  - `0%–100%` 全程零碰撞体穿透（`colPenMm = 0.000 mm`）、抗折线光滑度 `minCos = 0.844–1.000`（全部 `> 0.72`）、上胸净空（`xiaoan` 文胸 `+4.06..+14.64 mm` / 上衣 `+2.98..+9.29 mm`、`kaelina` 文胸 `-0.72..+33.81 mm` / 上衣 `+5.79..+18.47 mm`）、60Hz 变速率拖动无回拽闪烁（`minNormDot = 0.848–0.860`、单带 `0.081–0.086 ms < 0.10 ms`、静止自动休眠 `rms = 0.0`）；
  - 双层挂脖叠穿（`underwear_halter_bralette < top_halter`）径向分层严格单调递增、零串台、正常回收。
- **既有回归全绿**：
  - `Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**8/8 OK (7.541s)**（双角色 8 个细肩带 GLB 零回归）；
  - `Tests/test_material_scratch_matrix_025.py`：**6/6 OK (0.984s)**（31 件服装材质矩阵 Py↔JS 全一致）。
- **Chrome WebGL2 双角色视觉实测**：
  - `sheet_H1_xiaoan_top_halter.png`、`sheet_H1_kaelina_top_halter.png`、`sheet_H2_halter_bralette_and_stack.png` 均 `console_errors = 0`、`failed_requests = 0`；
  - 实机审图确认：双角色 `top_halter`（0% 露背金扣、20% 解扣微松、45% 顺滑无折线绕颈前滑、65%–100% 胸前双自由丝带自然垂荡与 `wave_hello` 抬臂随动）、`underwear_halter_bralette`（雾紫/暗梅蕾丝挂脖文胸）及小安双层挂脖叠穿全部通过。
- **既有目录计数断言说明（严格未私改）**：`Tests/test_wardrobe_stacking_engine_081.py:612` 与 `Tests/test_wardrobe_expansion.py:63` 仍硬编码 `len(PART_CATALOG) == 29`（新增 2 款内置挂脖模板后现为 `31`），待用户确认后同步更新。

### 2. 交付与资产流向
- **已导出双角色真实 GLB 与 AO**：`assets/live_parts/{xiaoan_full,kaelina_curvy}/{top_halter,underwear_halter_bralette}.glb`（增量 `--parts` 合入 `assets/live_parts/live_parts_index.json`，完整保留 `anime_head_3d` 与 `xiaoan_full` `anime_head_scale=1.09`）；
- **已生成双角色 2D 高清赛璐璐画纸**：`assets/sheets_hd/{xiaoan,kaelina}/{top_halter,underwear_halter_bralette}_{sheet,surface}_hd.png`；
- **已合入源码（13 文件，保留 `.bak.*` 回滚备份待实机确认后清理）**：`parts/part_spec.py`、`parts/build_parts.py`、`garments/state_engine.py`、`garments/character_registry.py`、`garments/character_profiles.py`、`assets/layered_reels/{xiaoan,kaelina}_full_body_idle_breathe/layered_reel.json`、`contracts/build_cel_wardrobe_sheets.py`、`pipeline/garment_gen.py`、`web/live_cloth_xpbd.js`、`web/wardrobe_state.js`、`web/wardrobe_stack_engine.js`、`web/asset_registry.js`；新增专项单测 `Tests/test_halterneck_garment_1d_xpbd_106.py`。

### 3. 挂脖张力与垂坠配重精修复验
- **3D 测地线绷紧拉弦（`parts/build_parts.py`）**：去除 `_add_halter_neck_straps` 的 `s_ease` 垂直起势、`6 mm` 前拱与 `62%` 锁骨凹陷吸附，改为纯直线测地线拉弦 `p0.lerp(p_side, s)` + 单侧凸起防穿模，胸口锚点微外移形成清晰的 `/   \` 紧绷三角提拉轮廓，并已重导双角色 4 个新 GLB；
- **贴身垂坠与搭扣配重重力（`web/live_cloth_xpbd.js`）**：收紧 `20%–65%` 切向引导消除 `45%` 侧向飘弧（`maxLatFlare` 由 `80–100 mm` 压降至 **`24.4–26.7 mm`**）、自由末端叠加 `1.65×` 搭扣配重重力 + `DENSE=160` 弦长重均衡（`maxSegRatio = 1.0001–1.0008`）；
- **复验实测**：
  - `Tests/test_halterneck_garment_1d_xpbd_106.py`（4 个新紧绷 GLB）：**5/5 OK (2.443s)**（全线 `colPenMm = 0.000 mm`、`45% minCos = 0.960–0.974`、`minNormDot = 0.8017–0.8420`、`0.082–0.083 ms/strap`）；
  - `Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**8/8 OK (7.049s)**；
  - Chrome WebGL2 更新拼图（`qa_106_tension/{H1_xiaoan,H1_kaelina,H2}`）：`console_errors = 0`、`failed_requests = 0`，目视确认 `0%` 正/侧 3/4 绷直拉弦与 `45%` 零侧飘均达标。

### 4. 解扣中段防“肩上羊角 / 水平前翘”物理重构复验（贴肤滑移重力折返）
- **根因闭环（`web/live_cloth_xpbd.js`）**：
  1. 用 **贴肤滑移重力折返波峰 `uFold(slip)`**（`0% -> 28%` 从后颈平滑移至前胸锚点，近常曲率圆弧折返半径仅 `~18–22 mm`，零向肩外甩、零水平前翘）替代全带同步俯仰摆动；
  2. 将纯重力交接由 `65%–68%` 提前至 **`38%–40%`**，彻底杜绝无颈部支撑的空中悬空拱弧；
  3. 增加零 GC 逐粒子 Rodrigues 帧间平行传输（`prevFrameT`/`prevFrameN`），60Hz 连续拖动 `minNormDot = 0.865–0.901`。
- **复验实测**：
  - `Tests/test_halterneck_garment_1d_xpbd_106.py`：**5/5 OK (2.597s)**；`Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**8/8 OK (7.269s)**；
  - 40 档全检（4 真实 GLB × `0.10..1.00`）：**40/40 PASS**（`pen = 0.00 mm`、`maxX <= 76.3 mm` 严守颈胸走廊、`15% tipZ` 由 `387 mm` 压降至 `161.6 mm`、单带 `0.059–0.063 ms`）；
  - 细粒度 `0%→100%`（含 `10%/15%/20%/25%/30%/35%/45%`）正面 + 48° 侧面 Chrome WebGL2 逐格实机拼图（`qa_106_fine_r2`）：`console_errors = 0`、`failed_requests = 0`，全角度零羊角、零前翘、零穿模目视通过。

### 5. 方案 A（真实搭颈垂背 → 贴肤斜滑过锁骨 → 纯重力胸前垂荡）实机复验
- **物理实现（`web/live_cloth_xpbd.js`）**：
  - `0%–25%`：后颈解扣后前段保持紧贴上胸至斜方肌，后段顺上背自然垂落（`tipZ = -69.5..-31.9 mm`），彻底消灭胸前倒 U 兔耳朵、肩上羊角与水平前翘；
  - `25%–45%`：经无奇点球面二次贝塞尔同伦贴肤外滑至胸前外侧并平滑交接纯重力（`guideStiff === 0` 自 `46%` 起，`r3Start = 0.45`）；
  - `45%–100%`：带金属扣配重的纯重力贴胸垂荡 + `#069` 自动休眠。
- **实测证据**：
  - `Tests/test_halterneck_garment_1d_xpbd_106.py`：**5/5 OK (3.012s)**；`Tests/test_strapped_garment_1d_xpbd_slip_physics_080.py`：**8/8 OK (7.955s)**；
  - 40 档全检 + 4 组单调 `maxY` 门禁：**40/40 PASS**（`pen = 0.00 mm`、60Hz 连续拖动 `minNormDot = 0.8435–0.8760`、单带 `0.063–0.073 ms`）；
  - Chrome WebGL2 正面 + 48° 侧面 + 180° 背面三视角逐档拼图（`qa_106_planA`，`console_errors = 0`、`failed_requests = 0`）全部目视通过。
