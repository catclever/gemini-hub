---
id: fix_cold_restore_refresh_and_title_loss_169
title: 修复冷备恢复后历史页面不自动刷新及会话标题丢失变更为 preview 的问题
status: completed
priority: high
tags:
- bugfix
- archive
- cold-restore
session: conversation://265d3d3f-d772-4f61-865a-b0a6de5c81de
---

# 修复冷备恢复后历史页面不自动刷新及会话标题丢失变更为 preview 的问题

## 任务目标与背景
Fix two bugs on cold-archive restore (`restore_deep`):
1. History View doesn't refresh after cold-archive restore: clicking a cold row sets `navigateAfterRestore=true` and closes the panel without marking `isHistoryDataDirty=true` / `dataDirtyVersion++`, so reopening History View serves stale `lastHistoryData` still showing the row as cold-archived. Add `markHistoryDataDirty()`, call it after mutating actions (`restore_deep`, `archive`, `unarchive`, `delete`, `auto_lifecycle`), and fire non-blocking `fetchAndRenderHistory()` after closing on `navigateAfterRestore` so memory cache stays fresh.
2. Conversation title changes after cold restore: `handleDeepClean` deleted `annotations/<uuid>.pbtxt`, and `handleRestore`/`rehydrateSqliteOnRestore` only rehydrated SQLite without recreating `.pbtxt` (`title` + `archived:false`) or notifying `language_server`. So navigating to the restored conversation caused `language_server` to blank `conversation_summaries.title` and History View fell back to 45-char `preview`. Fix by restoring `.pbtxt` (`archived:false` + `title:"..."`), updating empty `title` in existing `conversation_summaries` row, exposing `restoredTitle` in `handleRestore` payload, supporting optional `title` in `syncArchivedViaLanguageServerEnv` and a shared `syncConversationAnnotations(uuids, annotations)` helper in `web/archive_hook.js`, and calling it in `web/history_view.js` before `navigateToConversation(uuid)`. Also heal live `d6056968` title back to `刘海展开逻辑优化`.
Reference KB: ~/.gemini/Projects/antigravity-leviosa/kb/archived_annotation_pbtxt_sync_spec.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **语法与隔离单测（复用 `dev` 自测结果）**：3 个文件 `node --check` 全部通过（exit 0，`SYNTAX_OK`）；`node test_task_169.js` 隔离测试 **`11 passed, 0 failed`**（覆盖 `upsertPbtxtArchived` ×5、`rehydrateSqliteOnRestore` ×3、`syncArchivedViaLanguageServerEnv` ×1、`syncConversationAnnotations` 分批与委托 ×1、`history_view` 结构与无新 observer/rAF 检查 ×1）。
- **线上受损记录修复**：已通过 `ConversationService/UpdateConversation` 将 `d6056968-86e3-4741-bdcd-3ecc3531efa0` 的标题恢复为 `刘海展开逻辑优化`（`archived: false`），并确认写入 `annotations/d6056968-*.pbtxt`。
- **交付状态**：已备份 `.bak.js` 并合入执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`，待用户刷新窗口一并验收 `#168` + `#169` 后同步至 Git 仓并关单。

- **Git 交付凭证**：已同步至 `/Users/kael/Projects/antigravity-leviosa` 并提交推送至 `origin/main`，Commit SHA：`e15b3b6567a28d289e990f20ddf3a251482c17b7`（`e15b3b6`）。
