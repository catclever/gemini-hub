---
id: fix_project_name_breadcrumb_anchor_extraction_095
title: 修复系统更新后面包屑项目名改为a标签导致误抓取会话名的问题
status: completed
priority: high
tags:
- ui
- kanban
- bugfix
- project-opener
session: 4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

## 变更概述
Antigravity UI 更新后，顶栏面包屑中的项目名称节点由 `<span>` 变更为 `<a href="/?project=..." data-testid="breadcrumb-segment" aria-label="Project: <name>">`，而会话标题节点仍为 `<span data-testid="breadcrumb-segment" aria-label="Conversation: <title>">`。这导致 `web/project_opener.js` 中 `extractActiveProjectName()` 使用 `span[data-testid="breadcrumb-segment"] .truncate` 误抓取了会话标题而非项目名，进而使看板后端查询不到任何任务。
1. 修改 `web/project_opener.js` 的 `extractActiveProjectName()`：优先匹配 `[data-testid="breadcrumb-segment"][aria-label^="Project:"]`，并在遍历 `[data-testid="breadcrumb-segment"]` 及降级 `spans` 回溯时显式跳过 `aria-label` 为 `Conversation:` 的节点。
2. 同步更新 `web/topbar_color.js` 中 `:has(span[data-testid="breadcrumb-segment"])` 为标签无关的 `:has([data-testid="breadcrumb-segment"])`。
3. 同步更新至 Taichi 运行时目录。

## 验证结论
- `node --check` 语法检查 `web/project_opener.js` 与 `web/topbar_color.js` 均退出 0。
- `diff -u` 确认仓库源码与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/` 对应两文件完全一致。
- 通过 `debug_probe.js` 在真实 Antigravity DOM（CDP 9224）验证：旧选择器仅抓到 `"Injecting Custom Project Panel"`，新逻辑准确提取 `"antigravity-leviosa"`。
