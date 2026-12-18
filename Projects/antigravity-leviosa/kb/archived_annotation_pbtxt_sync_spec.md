---
title: Antigravity archived 持久化真源与单块对话防复活规范
description: Antigravity annotations/<uuid>.pbtxt archived 持久化真源与 conversations_fts
  单块覆盖避坑规范
date: '2026-12-18'
---

## 1. `archived` 状态的权威持久化机制
- Antigravity 对话归档状态的权威真源位于 `~/.gemini/antigravity/annotations/<uuid>.pbtxt`（含 `archived:true|false` 与 `archival_status_timestamp:{seconds:... nanos:...}`）及 `language_server` 内存态。
- 前端渲染层可通过 React `__reactContainer$`（有界 BFS，上限 200 节点）获取 `agentService.updateConversationAnnotations(uuids, { archived }, true)` 批量同步；CLI/无界面场景若存在 `ANTIGRAVITY_LS_ADDRESS` 与 `ANTIGRAVITY_CSRF_TOKEN` 可调用 `POST /product.v1.ConversationService/UpdateConversation`，离线/无服务时则由 `agy_archive.js` 的 `upsertPbtxtArchived` 保护原有字段（跳过引号内字符串）直接写盘。

## 2. 禁止仅修改 `conversations_fts` 导致的“单块对话复活”陷阱
- Antigravity 同步搜索索引时，会根据 `annotations/<uuid>.pbtxt` 重新覆盖 `conversations_fts` 中 `chunk_index = -1`（元信息行）和**最后一个文本块**（`max(chunk_index)`）的 `archived` 字段。
- 仅有 1 个文本块的短对话在 `conversations_fts` 中只有 `chunk_index = -1` 与 `0` 两行；若未同步 `.pbtxt` / `language_server`，两行都会被刷回 `archived = 0`，导致查询 `MAX(CAST(archived AS INTEGER))` 退回未归档并反复阻断 Stage 2 深归档。
