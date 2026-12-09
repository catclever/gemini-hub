---
id: deep_archive_sqlite_db_support_and_backfill_100
title: 适配 .db 轨迹深归档与恢复校验并完成 14 个 11 月归档回填
status: completed
priority: high
tags:
- archive
- sqlite
- history-api
session: bd397334-baa2-4c08-a648-2496eb128b34
---

### 问题诊断
Antigravity 底层已从 `conversations/<uuid>.pb` 迁移至单会话 SQLite `.db`（+ WAL），且 CLI 会话存储于 `~/.gemini/antigravity-cli/conversations/`：
1. `agy_archive.js` 仅打包/校验 `.pb`，导致 14 个 11 月深归档包缺失 `.db`，且 `restore` 会在无轨迹数据时重建 SQLite 幽灵行。
2. `conversation_history_api.js` `list` 未校验本地 `.db` 是否存在，导致本地已淘汰的 77 个会话继续显示为可加载。

### 改动内容
- 修复 [agy_archive.js](file:///Users/kael/Projects/antigravity-leviosa/web/agy_archive.js)（同步运行时与 `.bak.js` 备份）：
  - `handleDeepClean`：归档前执行 `PRAGMA wal_checkpoint(TRUNCATE)`，打包 `.db`（及非空 `-wal`/`-shm`）与 `.pb`，经 `tar -tzf` 强校验成员后再清理；级联子代理清理增加基于 `trajectory_metadata_blob.data` 的主会话保护并连带清理 `.db*`/`.pb`/`annotations/`/`presence/`。
  - `handleRestore`：支持 `restoredDb` 校验并刷新 mtime 防 `PruneAll` 立即误删；当 `.db` 与 `.pb` 均缺失时拒绝回写 `conversation_summaries` 幽灵行并报错退出。
- 修复 [conversation_history_api.js](file:///Users/kael/Projects/antigravity-leviosa/worker/conversation_history_api.js)（同步运行时与 `.bak.js` 备份）：
  - `list` 同时扫描 `antigravity/conversations` 与 `antigravity-cli/conversations`；缺失本地 `.db` 且已有深归档记录的会话转为冷归档入口，否则标记 `dataMissing: true`。
- 为 14 个 11 月深归档包从 `Antigravity` 回填完整 `.db`（14/14 PVE `PRAGMA quick_check == ok`），验证 `tar -tzf` 与 SHA-256，更新 `archive_index.json`，并将其中 8 个云端驱逐包重新 `offload` 至 `alist:115`。

## 验证结论
1. **质量验证**:
   - `node --check` & `cmp -s` 验证运行时与仓库 4 份 JS 文件均无语法错误且字节一致。
   - `/tmp/test_agy_archive` 隔离沙箱端到端通过：(a) `.db` 深归档打包+级联清理+保护转录中误引用的主会话 `.db`；(b) `.db` 冷恢复+`PRAGMA quick_check == ok`+mtime 刷新+SQLite 复活；(c) 残缺 tar 包恢复被拦截（exit 1）且 SQLite 无幽灵行；(d) `list` 正确识别 CLI `.db`、`coldArchived` 与 `dataMissing`。
   - 14/14 11 月深归档回填完毕（6 个本地 + 8 个 `alist:115` `localEvicted: true` 已验证）；live `conversation_history_api` `list` 返回 `total: 229, coldArchived: 33, dataMissingCount: 0`。
2. **交付记录**: 修改已同步至 `/Users/kael/Projects/antigravity-leviosa`（保留原有 4 个 UI 未提交改动文件未触碰，未 `git push`）。
