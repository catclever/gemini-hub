---
title: Antigravity .db 存储架构、500 上限淘汰机制与安全清理规范
description: Antigravity 500-DB PruneAll 上限、.pb->.db 迁移与 CLI 分库、trajectory_metadata_blob.data
  Protobuf 识别字段 5/6/17 及 SQLite immutable=1 只读避坑规范
date: '2026-11-27'
---

## 1. Antigravity 内置 500 文件淘汰上限 (`PruneAll`)
- Antigravity `v2.35.1+` 每次启动时由内置 `trajectorystore.(*Manager).PruneAll` 扫描 `~/.gemini/antigravity/conversations/*.db`，**仅按文件时间保留最新 500 个 `.db`**，其余连同对应 `brain/<uuid>` 一并物理删除（不会清理 `conversation_summaries.db` 中的索引行，从而产生 `"The conversation could not be loaded because its data was not found."` 幽灵列表项）。
- `.db` 不仅包含主会话，还包含所有子代理（1 对 1 独立 `.db`）。若子代理 `.db` 不随 `brain/` 一起清理，子代理会迅速占满 500 配额并挤掉早期主对话。

## 2. 单会话 `.db` 架构与权威主/子会话判定（严禁仅凭表或文本猜测）
- Antigravity 对话已从 `conversations/<uuid>.pb` 迁移为单文件 SQLite：`conversations/<uuid>.db`（WAL 模式）。
- CLI 轨迹（`source = 'CORTEX_TRAJECTORY_SOURCE_CLI'`）独立存储于 `~/.gemini/antigravity-cli/conversations/<uuid>.db`，而非 `antigravity/conversations/`；校验本地数据是否存在时必须同时扫描两个目录。
- `parent_references` 表在实测中恒为 0 行，**不可依赖**。权威判定主/子会话必须读取 `.db` 中 `trajectory_metadata_blob.data`（注意列名是 **`data`**，不是 `metadata`）的顶层 protobuf wire 字段：
  - **字段 `5`**：`parent_conversation_id`（UUID 字符串）
  - **字段 `6`**：`root_conversation_id`（UUID 字符串）
  - **字段 `17`**：`nesting_depth`（varint，`>= 1` 即为子代理）
  - 主会话仅含 `[1, 2, 3, 6, ...]`，不含字段 `5` 与 `17`。

## 3. SQLite 只读检查陷阱 (`mode=ro&immutable=1`)
- 对 WAL 模式 `.db` 仅用 `file:...?mode=ro` 连接仍会创建/修改同目录 `.db-shm` 的 mtime 为当前时间，导致依赖 `mtime` 的清理脚本将全部老对话误判为 `0.0h` 刚活跃。
- 批量离线只读扫描必须优先使用 `file:...?mode=ro&immutable=1`（完全不触碰 `-shm`），并忽略 `.db-shm` 及 0 字节 `.db-wal` 的 `mtime`。

## 4. 深归档/冷恢复规范
- `agy_archive.js` 在 `clean --deep` 前须执行 `PRAGMA wal_checkpoint(TRUNCATE)`，打包 `conversations/<uuid>.db`（及非空 `-wal`/`-shm`）和 `.pb`，并用 `tar -tzf` 校验成员后再删除源数据。
- `restore` 恢复 `.db` 后须刷新其 `mtime` 以防再次被 `PruneAll` 立即淘汰；若解压后 `.db` 与 `.pb` 均不存在，**严禁调用 `rehydrateSqliteOnRestore`** 制造幽灵条目。
