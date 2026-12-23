---
id: model_search_pin_reorder_151
title: 模型选择器支持收藏模型拖拽排序与末尾追加
status: completed
priority: medium
tags:
- frontend
- model-search
- ux
session: conversation://8ed3fdc7-8a93-41ed-9e51-a288c19ec814
---

# 模型选择器支持收藏模型拖拽排序与末尾追加

## 任务目标与背景
为 Antigravity 模型选择器（web/model_search.js）增加收藏（pinned）模型拖拽排序功能，并将新收藏行为改为追加到列表末尾。\n\n已确认设计方案：\n- 方案 A：基于 Pointer Events 的拖动手柄排序（在「常用模型」区悬停收藏行时显示 ⋮⋮ 拖动手柄，按住上下拖动实时重排并落盘，避开 Electron/fixed 浮层 HTML5 DnD 兼容坑，保留搜索框焦点且不触发误选）。\n- 新点亮 ★ 的模型追加到 prefs.pinned 末尾（不再插在最前面）。\n- 复用现有 prefs.pinned 有序数组与 savePrefs / saveRemotePrefs 原子持久化，不修改后端 worker。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

\n\n## 验证结论\n\n### 1. 质量验证（单次单测 + 实时 CDP 双向实测）\n- `dev` 沙盒单测：`node --check web/model_search_task_151.js && node --test web/test_model_search_task_151.js` → exit `0`，`5` suites / `24` tests / `24` pass / `0` fail（`82.10ms`），覆盖 `togglePinPref` 末尾追加与 `MAX_PINNED=8` 淘汰、`reorderPinPref` 相对键重排、`partitionBrowseRows` 混排顺序、`resolvePinDropTarget` 双向拖拽与防自遮挡、以及清理/防 HTML5 DnD 检查。\n- 合并后实时 CDP（端口 `9222`）热重载验证：\n  - 向下拖拽自遮挡 Bug 已修复：`midDragging=true`, `midDropAfter=true`, `[neon, hydrogen, carbon, helium]` → `[hydrogen, carbon, neon, helium]`（已恢复用户原始收藏顺序）。\n  - 向上拖拽验证通过：`[hydrogen, carbon, neon, helium]` → `[neon, hydrogen, carbon, helium]`。\n  - 双端持久化一致：`localStorage['leviosa_model_search_prefs_v1'].pinned` 与 `model_search_prefs_api?action=get` 返回的磁盘数组完全一致。\n  - `Escape` 中途取消拖拽验证通过：第一次 `Escape` 取消拖拽且面板保持打开，第二次 `Escape` 正常关闭面板。\n  - 末尾追加检查：`togglePinPref({ pinned: ['x', 'y'], recent: [] }, 'z').pinned` → `['x', 'y', 'z']`。\n\n### 2. 交付痕迹\n- Live 文件：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.js`（`4810` 行，`190371` bytes，SHA-256 `57e8b3d3c797569eddb8fe530e6ed5aae4afb1577d5614fe4ba1e42447865291`）。\n- 原始备份：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/model_search.bak.js`（`4380` 行，`173318` bytes，SHA-256 `aba0a705689bca35e7245dd025ce96bcb251b7d6d9697308e338c9fbc341664b`）。\n- 草稿 `model_search_task_151.js` 与 `test_model_search_task_151.js` 已清理。\n- 尚未同步/提交至 Git 仓库 `antigravity-leviosa`，待用户手工验收后由 `ops` 执行。

\n- **Git 同步与远端推送（用户验收后闭环）**：\n  - 仅同步并暂存 `web/model_search.js`（SHA-256 `57e8b3d3c797569eddb8fe530e6ed5aae4afb1577d5614fe4ba1e42447865291`），保留仓库原有 5 个无关未提交文件。\n  - 功能提交：`bcc80d0`（`feat(model-search): support pointer drag reordering for pinned models and append new pins`，`1 file changed, 434 insertions(+), 4 deletions(-)`）。\n  - 远端合并推送：合入 `origin/main` 的 `370d760`（`LICENSE`），生成合并提交 `df3c8a2`，推送 `370d760..df3c8a2 main -> main` 成功（使用 `-c http.version=HTTP/1.1`）。
