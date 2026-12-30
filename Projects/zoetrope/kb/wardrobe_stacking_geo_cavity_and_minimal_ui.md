---
title: Zoetrope 物理叠穿、几何内容空间与极简双视图衣橱架构规范
description: 'Zoetrope 真实 GLB 几何腔体物理叠穿引擎、四级紧绷、instanceId 形变解耦、极简双视图衣橱（4行大图标+回收站+独立换色）及实验性原尺码拟合与底裤零穿模完整架构（#081–#086,
  #090–#095）。'
date: '2026-12-30'
domain: wardrobe_stacking_ui_physics
---

# Zoetrope 物理叠穿、几何内容空间、极简双视图衣橱与实验性原尺码拟合架构（#081–#086, #090–#095）

## 1. 统一在身栈与物理叠穿引擎
- **核心模块**：`web/wardrobe_stack_engine.js`、`parts/geo_envelope.py`、`assets/live_parts/live_parts_index.json`（每件服装含真实毫米级 7 区域 `geo_envelope` 及 `compressed_zones`）。
- **数据结构**：
  - 统一 `wornItems[]`（每个实例持有唯一 `instanceId`、`assetId`、`partId`、`layerId`、`colorwayId`、左右侧状态、局部形变与战损隔离）+ `recentRemovedItems[]`。
  - 冻结公有接口 `window.ZoetropeWardrobe`（8 方法）、`window.ZoetropeStage`（34 方法）、`window.ZoetropeAccessories`（11 方法）、`web/player.js`（46 个具名导出）严格守恒。
- **四级紧绷求解器（无“忽略容量限制”开关）**：
  - `evaluateGeometricStackFit` 按真实 `.glb` 腔体半径计算 `Lv 0 合身 / Lv 1 微紧 / Lv 2 紧绷 / Lv 3 装不下`，联动 `#067` 环向压肉微凹与 `#065` 动作张力约束。
  - **严格单调底裤/三层防穿模规则（#095）**：
    - 任何覆盖 `underwear_bottom` / `bottom_shorts` 的外层下装按 `hips` 覆盖度获得平滑衰减的逆 Z 深度偏置与 XPBD 净空（`hem_lift` / `half_off` 时 `hipsCov < 0.25` 自动退化至 `0` 保持露出）；
    - 三层叠穿（`underwear_brief < bottom_shorts < bottom_skirt_*`）强制单调递增：被外裙覆盖的中层短裤保留 `-1.8 mm` 安全内收与 `0.0038` 中层偏置，外裙保证 `>= maxCovered + 0.0042`（达 `0.0080`），禁止中层反穿外裙；
    - `web/live_cloth_xpbd.js` `bodySurfaceProxy` 注入 `_curProxyExtraClearanceM = max(stackClearanceExtraM, max(0, clearanceBiasM - 0.0030))`（旧单件调用严格 `0.0`），彻底根治 Class B XPBD 裙装自然下垂压入底裤的问题；
    - 普通点击命中 Lv 3 几何阻塞下装时（非 `[＋叠]`）自动替换阻塞件并记入最近脱下，杜绝静默非法强叠。
- **同件禁叠与固定部位隔离（#084 / #091）**：
  - 同一件衣物禁止重复叠穿多层；
  - 所有 `hair` 及内置固定部位（`ear_acc`、`tail`）从衣橱列表彻底排除（`isClosetExcludedItem`），仅在 `🦊` 底部区管理；公主 3D 精模头严格单发型互斥；点击衣橱衣物禁止擅自切换角色。

## 2. 叠穿 × 撩起/褪下全链路解耦（#086）
- 所有 `morphs`、翻掀方向、左右单边脱下、能力探测、GPU 拾取（`pickLayerAtStageUv` 透传栈偏置与 `xpbdInstanceId` 并返回 `instanceId`）、战损/涂鸦/`#067`/`#065`/暴露评估全面以 `instanceId` 隔离。
- Pass 0 背面深度偏置清零（`isFrontFacing ? v_stackDepthBias : 0.0`）、折叠感知 `stackMorphFade`、`y >= 0.012` 地板限位、策略 A 物理联动（撩起内层时协同掀起可掀外层或受紧身不可掀外层上限约束）。

## 3. 极简双视图衣橱与底部互斥操作区（#082 / #084 / #085 / #090 / #092）
- **双视图**：仅保留 `身上` | `衣橱`（彻底移除前端 Lookbook 死代码与启动请求）。
- **`身上` 视图**：
  - 4 行无文字标签的解剖空间方形大图标矩阵（`64×64`，左外右内水平拖拽调序、Lv 3 弹回提示、跨行镜像联排、单击开底部操作栏、双击快脱）：`头/颈`、`上身`（含手套）、`下身·上`（严格要求 `hips` 覆盖，过膝袜/大腿袜仅落 `下身·下`，连裤袜/吊带袜/短裤/裙/裤/连衣裙入 `下身·上`）、`下身·下`（腿环按实际高度自动路由）。
  - 底部唯一四态互斥区 `#wardrobe-bottom-deck`：`最近脱下`（默认） | `🦊` 固定部位与公主双发型 | `⚙️` 物理面板 | 单件操作栏（含单件独立 Oklab 4 色切换 `WornItemInstance.colorwayId`，选中任意在穿图标立刻覆盖其他模式）。
- **`衣橱` 视图**：5 列紧凑小图 + 原生 `280px` 离屏渲染 `260×260` 悬浮大图（`web/garment_thumb_renderer.js` 使用 `Vn.z < 0.0` 判定背面，免疫反绕序网格发紫 `#093`）、已穿青绿边框、单击穿脱、角标 `[＋叠]` 穿最外层、多维筛选、`[管理]` 批量多选 + 底部折叠 `回收站`（`POST /api/assets/wardrobe/recycle-bin`，`hidden_builtin_ids` 软隐藏严守 `#050` 内置只读防线）。

## 4. 实验性原尺码拟合开关（#092 / #094 / #095）
- `#live-exp-cross-size-toggle-btn`（`🧪 原尺码拟合`，默认 OFF），仅对显式归属 `xiaoan` / `kaelina` 且跨角色穿着的服装生效，通用无标签服装始终保持 `auto`。
- Undersize（小安穿公主）与 Oversize（公主穿小安）均使用臀峰/胸峰下方锚点（裙 `0.50`/`0.52`、上衣 `0.68`）、锥形水平微扩与双向 XPBD 额外净空，并支持 Undersize 自动撑开/扣不上形变下限（`autoMorphFloor`：`state_front_open` / `state_collar_loose` / `state_drop_peek`）。
