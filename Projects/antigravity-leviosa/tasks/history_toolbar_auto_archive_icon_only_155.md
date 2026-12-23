---
id: history_toolbar_auto_archive_icon_only_155
title: 自动归档按钮改为纯图标并移至刷新按钮左侧
status: completed
priority: low
tags:
- ui
- history
- ux
session: conversation://4853eade-bf7f-4507-96ff-33afc1c6986d
---

## 变更概述
调整历史大厅顶部操作栏按钮布局与形态：
1. `Clean Subagents`（`#leviosa-clean-subagents-btn`）保持文字 + 图标形态。
2. `Auto Archive`（`#leviosa-auto-archive-btn`）移至刷新按钮（`#leviosa-refresh-btn`）左侧，改为纯图标方形按钮（`h-8 w-8 rounded-lg`，图标 `14x14`，与刷新按钮样式完全一致）。
3. 同步移除已删除的 `autoArchiveLabel` DOM 引用，巡检/归档状态反馈改为通过 `title` 提示与 `animate-pulse` 视觉动画呈现。

## 验证结论
1. **质量验证**：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view.js` 语法检查通过（退出码 0）。
2. **交付记录**：已同步至 `/Users/kael/Projects/antigravity-leviosa/web/history_view.js` 并经 `cmp -s` 字节校验完全一致（`SYNC_OK`）。
