---
id: conversation_collections_backend_and_archive_exemption_118
title: 实现对话收藏磁盘持久化后端与自动归档双豁免逻辑
status: completed
priority: high
tags:
- backend
- archive
- collections
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 实现对话收藏磁盘持久化后端与自动归档双豁免逻辑

## 任务目标与背景
实现对话收藏（Favorites）与 Pinned 快照的原子磁盘持久化后端、30天自动归档双豁免逻辑，以及手动归档/删除自动移出收藏的联动。

### 核心要求
1. **新建后端 Worker `worker/conversation_collections_api.js`**：
   - 参考 `worker/model_search_prefs_api.js` 的原子写盘与 Base64URL 解码规范（临时文件 + `fs.renameSync`，兼容 URL 编码 `%2B`/`%2F`/`%3D`）。
   - 存储路径：`~/.gemini/antigravity/conversation_collections.json`（支持 `LEVIOSA_TEST_CONVERSATION_COLLECTIONS_PATH` 环境变量覆盖以便单测）。
   - 数据结构：`{ version: 1, updatedAt, favorites: [{ id, title, project, addedAt }], pinnedSnapshot: { updatedAt, ids: [] } }`（所有 UUID 统一校验并小写化去重）。
   - 严禁在 Worker 模块作用域跨请求缓存可变业务状态（防止 `nocache=1` 清空状态）。
   - 支持 `action`：`get`、`save`（`payload_b64`）、`add`（单个收藏，支持 query 或 `payload_b64`）、`remove`（按 `uuid` 移出收藏）、`sync_pinned`（更新 `pinnedSnapshot.ids`）、`list`（合并 `conversation_summaries.db`、`conversations_fts`、`archive_index.json` 的实时标题/项目/相对时间/运行状态/归档冷备状态返回完整列表；读取任何 `.db` 若涉及轨迹文件须用 `mode=ro&immutable=1`）。
2. **自动归档双豁免 `web/agy_archive.js`**：
   - 在 `collectActiveKanbanLockedSessions` 或新增的 `collectProtectedSessions`（被 `handleLifecycle` 调用）中读取 `conversation_collections.json`（支持 `LEVIOSA_TEST_CONVERSATION_COLLECTIONS_PATH`）。
   - 将所有 `favorites` 中的 UUID（`reason: 'favorite_conversation'`）与 `pinnedSnapshot.ids` 中的 UUID（`reason: 'pinned_conversation'`）加入锁定表，确保 Stage 1（Active -> Shallow）与 Stage 2（Shallow -> Deep + Cloud Offload）均跳过它们并计入 `lockedSkipped`。
3. **手动归档/删除自动清理收藏 `worker/conversation_history_api.js`**：
   - 当 `action === 'archive'` 或 `action === 'delete'` 成功时，自动从 `conversation_collections.json` 的 `favorites` 中移除该 UUID（若存在）。

### 知识库参考（可按需阅读）
- `~/.gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/taichi_raw_query_base64_corruption.md`
- `~/.gemini/Projects/antigravity-leviosa/kb/graveyard/taichi_worker_nocache_chunk_session_loss.md`

### 验收标准
- 编写针对 `conversation_collections_api.js`、`agy_archive.js`（Stage 1 & Stage 2 豁免含 `dryRun` 与实际执行）及 `conversation_history_api.js` 归档清理的 Node 自动化测试（在隔离临时目录运行），全部通过。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证（单测单次执行）**：
  - `node /Users/kael/.gemini/antigravity/brain/54109084-e82e-4c00-b588-76d93d3e5a93/scratch/test_task_118_collections.js`：6/6 全部通过（exit code 0），覆盖 `conversation_collections_api` 原子读写与 Base64URL `%2B/%2F/%3D` 编解码、`agy_archive` Stage 1 & Stage 2 对 `favorites` / `pinnedSnapshot` 双豁免、及 `conversation_history_api` 手动归档/删除自动清理收藏。
- **交付轨迹**：
  - 运行目录已合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`（`worker/conversation_collections_api.js`、`web/agy_archive.js`、`worker/conversation_history_api.js`）。
  - Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 已同步提交（Commit `afaab9e` on `main`，本地待推送）。
