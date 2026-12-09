---
id: subagent_db_gc_and_pve_conversation_recovery_034
title: 升级 clean_subagents.py 支持全量子代理 .db 清理并从 PVE 恢复 73 个历史对话
status: completed
priority: high
tags:
- subagent-gc
- recovery
- antigravity
session: bd397334-baa2-4c08-a648-2496eb128b34
---

### 背景与根因
Antigravity 内置 `trajectorystore.(*Manager).PruneAll` 在启动时会清理超过最新 **500** 个 `conversations/*.db` 的旧对话；旧版 `clean_subagents.py` 仅清理 `brain/<uuid>`，遗留 422 个子代理 `.db`（占比 76.6%，~1 GB）挤占 500 上限，导致早期主对话（含 `agent_k`）被内置淘汰，触发 `trajectory <uuid> not found`。

### 改动内容
- 升级并三端同步 [clean_subagents.py](file:///Users/kael/.gemini/config/scripts/clean_subagents.py)（同步至 `taichi/apps/com.google.antigravity/scripts/` 与 `Projects/antigravity-leviosa/scripts/`）：
  - 基于 SQLite `?mode=ro&immutable=1`（防止创建 `-shm` 重置 mtime）解析 `trajectory_metadata_blob.data` protobuf 字段 `5`（`parent_conversation_id`）、`6`（`root_conversation_id`）及 `17`（`nesting_depth >= 1`）。
  - 在清理 `brain/<uuid>` 时同步清理 `conversations/<uuid>.db`（含 `-wal`/`-shm`/`.pb`）、`annotations/<uuid>.pbtxt`、`presence/<uuid>*` 及 `conversation_summaries` / `conversations_fts` 中已确认的子代理行，统一按最晚 mtime（忽略 `.db-shm` 与 0B `.db-wal`）防误删，并强制保护主会话、运行中会话及当前会话，且在沙箱无 `conversations/` 权限时优雅降级退出 `0`。
- 从只读备源 `Antigravity` 拉取并恢复 73 个 IDE 主对话 `.db`（72 个直出 + 1 个通过 `sqlite3 .recover` 修复的 `94c7b30b`）及 67 个缺失 `brain/` 目录；导出 4 个不可恢复幽灵记录 FTS 备份后清除其幽灵索引行，移除空目录 `agyhub_summaries_proto.pb` 与 3 个未索引 `.db.corrupted*` 残留。

## 验证结论
1. **质量验证**:
   - `python3 -m py_compile` & `cmp -s` 验证三份 `clean_subagents.py` 字节级一致；全量清理共移除 **410** 个子代理目标（123 brain dirs / 481 files / 403 sqlite rows），释放 **1722.40 MB**，本地 `.db` 从 547 降至 **144**；主会话与运行中会话被明确保护（0 误删）；沙箱 `--dry-run` 降级退出 `0`。
   - 73 个恢复的 IDE `.db` 全部通过 `PRAGMA quick_check == ok`（含全部 196/196 非失踪 IDE DB）；本地总 `.db` 为 **219**（远低于 500 上限）；`agent_k` 三条受损对话（`46623f3c`, `95657488`, `4bd819c1`）经 live `GetCascadeTrajectory` 返回 HTTP 200（125/60/206 steps）；`list` API 冒烟测试 `total: 229, dataMissingCount: 0, agent_k_missing: 0`。
2. **交付记录**: 已在本地三处脚本及运行时目录落盘生效；按计划未执行 `git push`。
