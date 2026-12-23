---
id: add_history_view_close_button_154
title: 为对话历史页面右上角增加关闭按钮
status: completed
priority: low
tags:
- ui
- history
- ux
session: conversation://4853eade-bf7f-4507-96ff-33afc1c6986d
---

## 变更概述
在历史大厅页面（`#leviosa-history-view`）顶部 Sticky Header 右上角 `#leviosa-history-counter` 右侧新增关闭按钮 `#leviosa-history-close-btn`（`×` 图标，样式与现有按钮保持一致，提示 `Close (Esc)`），点击即调用 `toggleHistoryView(false)` 收起面板。

## 验证结论
1. **质量验证**：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view.js` 语法检查通过（退出码 0）。
2. **交付记录**：已同步至 `/Users/kael/Projects/antigravity-leviosa/web/history_view.js` 并经 `cmp -s` 字节校验完全一致（`SYNC_OK`）。

### 布局修正（防止标题栏换行）
- 将 `#leviosa-history-close-btn` 移出 `max-w-2xl` 标题行流，改为面板右上角零占位 sticky 锚点（`top: 16px; right: 20px; z-index: 30`）浮动悬浮，不再挤压标题与统计数字。
- 为标题 `<h1>` 与 `#leviosa-history-counter` 增加 `whitespace-nowrap`（标题加 `shrink-0`），确保单行稳定对齐。
- `node --check` 通过，已同步至仓库并经 `cmp -s` 校验 `SYNC_OK`。
