---
id: cold_archive_timestamp_and_option_b_sorting_168
title: 修复冷备时间戳歧义与归档列表排序（方案 B：真实时间混排、老冷备沉底）
status: completed
priority: medium
tags:
- archive
- history-view
- ux
session: conversation://265d3d3f-d772-4f61-865a-b0a6de5c81de
---

# 修复冷备时间戳歧义与归档列表排序（方案 B：真实时间混排、老冷备沉底）

## 任务目标与背景
Implement Option B (mixed sorting by true conversation activity time, approximate legacy cold archives sunk to the bottom) to eliminate cold-archive timestamp ambiguity and sort inversion in History View:
1. Snapshot `last_modified_time` and `last_user_input_time` in `extractSqliteMetaFromDb()` (`web/agy_archive.js`), and prevent `handleDeepClean()` best-effort shallow fallback from overwriting an earlier `lastShallowAt`.
2. Separate original activity time vs deep-archive time in `worker/conversation_history_api.js` (`action === 'list'`):
   - Cold-archived items: `lastModTime` = `sqliteMeta.last_modified_time` -> `sqliteMeta.last_user_input_time` -> `deepArchive.timestamp` (`timeIsApproximate: true` on fallback); also expose `deepArchivedAt` and `deepArchiveRelativeTime`.
   - Local archived items: expose `shallowArchivedAt` (from `archive_index[uuid].lastShallowAt`).
   - Sorting: keep exact-timestamp items sorted descending by `lastModTime` and sink `timeIsApproximate` cold archives to the bottom (sorted descending by `deepArchivedAt`); compute `group.latestTime` from non-approximate items when available.
3. Clarify History View rendering (`web/history_view.js`):
   - Exact cold archives show original `relativeTime` with tooltip containing both 最后活跃 and 冷备于.
   - Approximate legacy cold archives (missing `sqliteMeta.last_modified_time`) display `冷备 <deepArchiveRelativeTime>` with tooltip explaining original timestamp wasn't snapshotted.
   - Local shallow-archived items show tooltip with 浅归档于 date & expected +30d Stage 2 date.
   - Keep Option B ordering inside both `Archived (N)` drawer and `Archived` filter / timeline views.
Reference KB: ~/.gemini/Projects/antigravity-leviosa/kb/archived_annotation_pbtxt_sync_spec.md, ~/.gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **语法与隔离单测（复用 `dev` 自测结果）**：3 个文件 `node --check` 全部通过（exit 0，`SYNTAX_OK`）；`node test_task_168.js` 隔离测试 `ALL_TESTS_PASSED (4/4)`（覆盖 `extractSqliteMetaFromDb` 快照、`updateIndex`/`handleDeepClean` 保留 `lastShallowAt`、`conversation_history_api` 时间归一化/方案 B 排序/`group.latestTime`、`history_view` 4 种状态显示与 Tooltip）。
- **线上 API 实测**：请求 `http://127.0.0.1:9216/.../conversation_history_api?action=list&filter=archived&nocache=1` 返回 `success=True, total=231, totalColdArchived=81`；`taichi_launcher`（`latestTimeIsApproximate=False`）前段严格按真实时间倒序 `16d → 20d → 26d → 1mo → 2mo → 3mo`（带 `shallowArchivedAt`），末段历史近似冷备 cleanly 置底按 `deepArchiveRelativeTime` 倒序 `11d → 15d → 15d → 1mo → 1mo`（`approx=True, cold=True`）。
- **交付状态**：已备份 `.bak.js` 并合入执行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`，待用户刷新窗口确认 UI 展示后由 `ops` 同步至 Git 仓并关单。

- **Git 交付凭证**：已同步至 `/Users/kael/Projects/antigravity-leviosa` 并提交推送至 `origin/main`，Commit SHA：`e15b3b6567a28d289e990f20ddf3a251482c17b7`（`e15b3b6`）。
