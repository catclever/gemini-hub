---
id: fix_history_panel_close_on_old_convo_select_117
title: 修复历史页面选中部分老对话后未自动关闭的问题
status: completed
priority: medium
tags:
- ui
- history
- navigation
- bugfix
session: conversation://4853eade-bf7f-4507-96ff-33afc1c6986d
---

## 变更概述
修复在历史大厅点击部分老对话（含冷备恢复与本地路由跳转异常场景）后历史页面未及时关闭的问题：
1. 普通会话行点击时，调整为先立即执行 `toggleHistoryView(false)` 关闭历史大厅，再包裹 `try/catch` 执行 `navigateToConversation(convoId)`，避免旧会话路由或侧边栏兜底跳转异常阻塞面板关闭。
2. 冷备会话（`coldArchived`）点击确认拉回恢复期间，在行右侧展示 `Restoring...` 状态提示；恢复成功后直接关闭历史大厅并跳转会话，不再先阻塞等待 `await fetchAndRenderHistory()` 全量刷新。

## 验证结论
1. **质量验证**：`node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/history_view.js` 语法检查通过（退出码 0）。
2. **交付记录**：已通过 `cmp -s` 校验运行时与仓库 [`web/history_view.js`](file:///Users/kael/Projects/antigravity-leviosa/web/history_view.js) 字节级一致（`SYNC_OK`）。
