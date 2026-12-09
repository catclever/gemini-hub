---
id: fix_pm_dashboard_session_conversation_uri_prefix_107
title: 修复 pm_dashboard_api 的 normalizeSessionUuid 兼容 conversation:// 前缀以找回历史任务关联
status: completed
priority: high
tags:
- backend
- kanban
- bugfix
- session
session: 4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

## 变更概述
修复 `worker/pm_dashboard_api.js` 中的 `normalizeSessionUuid()`，使其兼容以 `conversation://`（大小写不敏感）为前缀的会话 URI（及可选尾斜杠和外围引号），在剥离前缀并校验标准 UUID 后统一归一化为小写 UUID，实现零磁盘数据改动直接恢复所有历史任务的会话关联。
同时已将更新同步至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/pm_dashboard_api.js`，并通过 Taichi `?nocache=1` 刷新运行中 Worker 的内存模块缓存。

## 验证结论
- `node --check /Users/kael/Projects/antigravity-leviosa/worker/pm_dashboard_api.js` 通过（退出码 0）；`diff -u` 确认开发仓库与 Taichi 运行目录完全一致。
- 沙盒单测覆盖裸 UUID、`conversation://<uuid>`、大小写混合加引号及尾斜杠 `"CONVERSATION://<UUID>/"`、`conversation://null`、`conversation://not-a-uuid`，以及 `complete_task` 同会话并发兄弟任务引用计数 GC 保护（`sibling_active_tasks: 1`），全部断言通过。
- 刷新 `127.0.0.1:9216` Taichi Worker 缓存后实测 `get_tasks` 会话关联数量恢复：`Finnegan` 103 → 166（+63，其中 164 匹配 SQLite/冷备详情）、`gemini` 13 → 37（+24，全部匹配详情）、`antigravity-leviosa` 80 → 106（+26，其中 105 匹配详情）。
- 全量扫描 `~/.gemini/Projects/*/tasks/*.md`，确认 0 个 `conversation://` 会话字段遗漏。
