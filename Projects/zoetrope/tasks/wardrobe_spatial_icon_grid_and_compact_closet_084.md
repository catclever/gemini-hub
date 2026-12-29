---
id: wardrobe_spatial_icon_grid_and_compact_closet_084
title: Phase 4：在穿方形图标矩阵（左外右内拖拽）、固定部位折叠与紧凑小图衣橱
status: in_review
priority: high
tags:
- wardrobe
- ux-redesign
- drag-drop
- compact-closet
session: conversation://ffdf8c26-ef7a-4429-8cf3-ff69658ac786
---

# Phase 4：在穿方形图标矩阵（左外右内拖拽）、固定部位折叠与紧凑小图衣橱

## 任务目标与背景
按公主的实机体验反馈，重构「身上」与「衣橱」的核心微交互体验并堵住同一件衣物重复叠穿漏洞：

### 核心需求（7 项逐条落地）
1. **禁止同一件衣服重复叠多层**：`equipWardrobeItem`（含 `+叠`）严格按单品唯一身份（`assetId` / `(layerId, variantId, sourceCharacter)`）去重，已穿在身上的同一件衣服禁止再次叠穿并给出轻量提示。
2. **「身上」页去噪**：隐藏/移除顶部「独立内衣」「完整日常」等旧预设快捷按钮（零视觉占位）。
3. **「身上」按身体部位分行的方形小图标矩阵 + 左右拖拽调里外层**：
   - 按身体位置分行（`头/颈`、`上身`、`下身`、`手/足`），每行仅展示方形小图标（`~52×52` 3D 缩略图）；
   - **左外右内**（每行左侧为外侧，右侧为内侧），支持水平拖拽调整里外层顺序；
   - 拖拽若触发 `#083` Lv 3 爆容无法移入目标位，执行**弹回动画**并弹出清晰原因提示；
   - 图标上仅保留紧凑紧绷/微紧角标提示，完整详情仅在**悬浮小图标**或**打开底部操作栏**时展示；
   - **单击**选中打开底部操作栏，**双击**快速脱下。
4. **底部统一操作栏 ↔ 「最近脱下」互斥区**：
   - 操作栏固定在所有衣物行最下方，支持手动点 `✕` 关闭（或再点一次当前图标关闭）；
   - 未打开操作栏时，该位置展示「最近脱下」小图标栏，单击一键快速穿回。
5. **固定身体饰件（头发、兽耳、尾巴等）独立折叠栏**：
   - 从主在穿衣物行中剥离，置于「最近脱下 / 操作栏」正下方，**默认收起**、点击展开；
   - 仅支持单击切换「穿上 / 脱下」（带边框高亮），无状态滑块与拖拽。
6. **「衣橱」升级为小图标网格 + 悬浮大图 + 边框在穿 + 单击穿脱 + 特殊外叠按钮**：
   - 默认以紧凑 4 列方形小图标展示（~72×72 3D 缩略图），**悬浮弹出大图预览浮层**（176×176 大图 + 名称/分类/标签，不遮挡点击）；
   - 已穿上的单品通过高亮边框清晰标识；
   - **单击图标本体** = 智能穿脱（未穿按自然层深穿/替换，已穿直接脱下）；
   - **特殊 `[+叠]` 按钮** = 明确尝试**穿在最外面**（Lv 0/1/2 直接叠到最外层并触发真实微紧/紧绷；Lv 3 物理装不下则拦截提示原因，附一键「穿在内层」或「替换」；已穿同件禁止重复叠穿）。

### 红线守恒
- 保持 `100% <label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、`player.js` 46 exports / `ZoetropeStage` 34 方法 / `ZoetropeAccessories` 11 方法 / `ZoetropeWardrobe` 冻结 API、`UNPACK_PREMULTIPLY_ALPHA_WEBGL = false`、Pass 0/1 采样器红线。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Verification）
- **合并后 6 套件全量回归（31/31 OK）**：
  - `uv run python -m unittest Tests/test_spatial_icon_grid_and_compact_closet_084.py Tests/test_unified_closet_two_view_082.py Tests/test_glb_cavity_and_tightness_083.py Tests/test_lightweight_panel_076.py Tests/test_bidirectional_linkage_077.py Tests/test_workbench_overhaul_059.py -v`（并同步更新 `test_workbench_overhaul_059.py` 第 562 行预期顺序对齐 4 行解剖分区序）：**31/31 OK**（`#084` 4/4、`#082` 5/5、`#083` 4/4、`#076` 4/4、`#077` 4/4、`#059` 10/10）。
  - 全部 7 项需求及 4 行 `.glb` 自动跨区联动（`头/颈 · 上身 · 下身·上 · 下身·下`，过膝袜仅入 `下身·下`、腿环按实际高度动态落位）均通过自动化验证，红线全守（100% `<label for>`、0 重复 ID、0 正 `tabindex`、0 启动预加载、冻结 API `46 / 34 / 11 / 8`、无忽略容量开关）。

### 2. 交付追踪（Delivery Trace）
- 新增文件：`Tests/test_spatial_icon_grid_and_compact_closet_084.py`。
- 合并落盘：`web/wardrobe_stack_engine.js`、`web/wardrobe_controller.js`、`web/asset_manager_controller.js`、`web/index.html`、`web/styles.css` 及 4 份配套前端契约测试（原件备份于 `/tmp/zoetrope_bak_084/`，草稿已清）。
- 状态：`in_review`（与 `#085` 一并交由公主实机验收）。
