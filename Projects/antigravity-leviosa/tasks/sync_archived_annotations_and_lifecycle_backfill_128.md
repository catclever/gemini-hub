---
id: sync_archived_annotations_and_lifecycle_backfill_128
title: 修复单块对话浅归档被 Language Server 刷回未归档并同步持久化 annotations 状态
status: completed
priority: high
tags:
- bugfix
- archive
- lifecycle
session: conversation://265d3d3f-d772-4f61-865a-b0a6de5c81de
---

# 修复单块对话浅归档被 Language Server 刷回未归档并同步持久化 annotations 状态

## 任务目标与背景
Fix Stage-1 auto-archive and History View archive/unarchive persistence so single-chunk conversations are not reverted to archived=0 by Antigravity language_server:
1. Frontend sync helper (in web/archive_hook.js & web/history_view.js): traverse #root[__reactContainer$] (bounded max 200 nodes, on-demand) to call agentService.updateConversationAnnotations(uuids, { archived }, true). Call after auto_lifecycle (both startup 10s sweep in archive_hook.js and manual Auto Archive in history_view.js) for stage1Executed + annotationBackfillUuids, and after History View archive/unarchive actions.
2. Backend/CLI fallback & drift backfill (in web/agy_archive.js & worker/conversation_history_api.js): add .pbtxt annotation persistence helper (respecting AGY_WORKSPACE_ROOT, preserving existing fields, calling ConversationService/UpdateConversation when ANTIGRAVITY_LS_ADDRESS + ANTIGRAVITY_CSRF_TOKEN exist in env); in handleLifecycle collect already-archived (fts=1, non-locked) conversations missing `archived:true` in annotations/<uuid>.pbtxt into `annotationBackfillUuids` so existing drifted conversations are healed.
3. Reference KB: ~/.gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md, ~/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **语法与隔离单测（复用 `dev` 自测结果）**：`node --check` 4 个文件全部通过（exit 0）；`node test_task_128.js` 隔离集成测试 `6/6 checks passed`（覆盖 `.pbtxt` 字段保留与转义、`dryRun` 零变更、`handleLifecycle` Stage 1 + 漂移回填 + LS RPC、Worker `archive`/`unarchive`、前端 `syncConversationArchivedAnnotations` 25 条分批与异常隔离）。
- **线上实测愈合**：执行 `agy_archive.js lifecycle --force` 分两轮完成全部 `43 + 6 = 49` 个待浅归档单块对话与 `64` 个 `.pbtxt` 漂移会话的同步修复；随后复测 `--dry-run` 返回 `stage1Candidates=0, annotationBackfillUuids=0, lockedSkipped=32, errors=0`，全库 `fts=1 && pbtxt=true` 已从 `23` 提升至 `136`。
- **交付状态**：已合入执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`（保留 `.bak.js` 备份），待用户刷新页面/验收确认后由 `ops` 同步至 Git 仓并标记 `completed`。

- **Git 交付凭证**：已同步至 `/Users/kael/Projects/antigravity-leviosa` 并提交推送至 `origin/main`，Commit SHA：`3f6e5fb0921a1bf416b4a19f5787f8731f6fd31d`（`3f6e5fb`）。
