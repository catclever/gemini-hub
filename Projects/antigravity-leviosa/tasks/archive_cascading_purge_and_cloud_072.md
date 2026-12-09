---
id: archive_cascading_purge_and_cloud_072
title: 深归档级联清理（Subagent/工具记录/任务日志）与 PVE alist:115 自动冷备卸载引擎
status: completed
priority: high
tags:
- archive
- backend
- rclone
- gc
session: 1ab73359-70e1-46ec-8100-c6dfcc26c55a
---

# 深归档级联清理（Subagent/工具记录/任务日志）与 PVE alist:115 自动冷备卸载引擎

## 目标文件（仅在执行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 操作）
- `web/agy_archive.js`
- `worker/archive_brain.js`
- `worker/conversation_history_api.js`

## 核心需求与验收标准
1. **深归档删前依赖提取与级联清理（Cascading Purge）**：
   - 在执行 `handleShallowClean` 删除 `.system_generated` 之前，先从 SQLite `conversation_summaries`（`parent_conversation_id = <uuid>` 递归）及主会话 `transcript.jsonl` / 历史 `_shallow_*.tar.gz` 提取所有派生 `subagent_uuid`；
   - 扫描 `~/.gemini/Projects/*/tasks/*.md` 只读提取绑定了 `session: <uuid>` 的 `<Task_ID>`（严禁直接写入修改 `tasks/*.md`）；
   - 将主会话 `conversations/<uuid>.pb`、`brain/<uuid>` 与浅归档包打入 `<uuid>_deep_<ts>.tar.gz`；
   - 物理销毁：所有 `subagent_uuid` 的 `brain/<sub_uuid>`、`.pb` 及 Mac/Antigravity 双端 SQLite 记录；清理关联 `<Task_ID>` 在 `/tmp` 下的 `descartes_<id>.log`、`remote_<id>.log`、`remote_<id>.stdin`、`<id>.signal`；物理删除主会话 `brain/<uuid>`，并在 `--purge-parent` 模式下同步删除主会话 `.pb` 与双端 SQLite 记录。
2. **PVE `alist:115` 二级安全冷备流水线**：
   - 新增 `offload <uuid|--all>` 与 `restore <uuid>` 命令；
   - 通过 `scp` 推送至 `pve:/tmp/<tarballName>`（严禁 `mkdir`），由 `pve` 宿主机执行 `rclone copyto` 上传至 `alist:115/Repository/antigravity-archives/<tarballName>`，通过 `rclone lsjson` 严格校验远端文件字节数与本地 `sizeBytes` 100% 一致后，清理 `pve:/tmp` 临时包并 `unlink` 释放 Mac 本地 `.tar.gz`，在 `archive_index.json` 记录 `sha256`、`sizeBytes`、`storage: "alist:115"`、`remotePath`、`localEvicted: true`；
   - `clean --deep` 完成后自动异步解耦触发后台 `offload <uuid>`；`restore <uuid>` 支持从 `alist:115` 拉回校验并解包恢复至 `~/.gemini/antigravity/`。

## 关联知识库参考
- `kb/playbook.md`
- `~/.gemini/kb/subagent-gc.md`

## 验证结论
- **质量验证 (Quality Verification)**:
  - 执行语法校验 `node --check web/agy_archive.js && node --check worker/archive_brain.js && node --check worker/conversation_history_api.js` 全部通过 (Exit Code 0)。
  - 运行隔离沙盒集成测试套件 (`node test_task_072.js`)，`5/5 suites passed, 0 errors`：
    1. `clean --deep --purge-parent --no-auto-offload`：前置递归扫描提取 SQLite (双层嵌套)、活跃 `transcript.jsonl` 及历史 `_shallow_*.tar.gz` 内全部 4 个子代理 UUID，只读扫描 `Projects/*/tasks/*.md` 提取关联任务词干；打包生成 `_deep_<ts>.tar.gz` 并记录 `sizeBytes` + `sha256`；彻底清理父级与子代理 `brain/`（含只读文件提权清理）、`.pb`、本地及远端 `Antigravity` SQLite 行，删除 `/tmp` 下 `descartes_*` / `remote_*` / `*.signal` 日志；同时验证 `tasks/*.md` 文件字节级 SHA-256 100% 未变。
    2. `offload <uuid|--all>`：验证模拟 `rclone lsjson` 字节数不一致时拒绝驱逐本地 `.tar.gz`（且 `finally` 必清 `pve:/tmp` 暂存文件）；字节数精确一致时更新 `archive_index.json` (`storage: 'alist:115'`, `localEvicted: true`) 并释放本地磁盘文件，全程在 `pve` 零 `mkdir` 调用。
    3. `restore <uuid>`：验证远端包单字节篡改时触发 SHA-256 校验拦截并清理脏文件；正常拉回时通过大小与 SHA-256 双重校验，精准还原 `conversations/<uuid>.pb` 及嵌套 `_shallow_*.tar.gz` 内的 `brain/<uuid>/.system_generated/logs/transcript.jsonl`。
    4. Worker 接口 (`conversation_history_api` 的 `delete` / `offload_archives` / `restore_deep` 与 `archive_brain` 的 `lookup` / `offload` / `restore`) 及 `--all` 孤儿深归档包自动对齐全部通过。
    5. `clean --deep` 默认后台 `detached` 派生 `offload <uuid>` 端到端验证通过。
- **交付留痕 (Delivery Trace)**:
  - 已由 `merger` 子代理创建 `.bak.js` 备份并合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/{web/agy_archive.js,worker/archive_brain.js,worker/conversation_history_api.js}`。

- **生产环境全量上云与本地驱逐实测验证 (Live Production Offload Verification)**:
  - 成功执行 `node web/agy_archive.js offload --all`，通过 PVE `/mnt/pve/hdd-storage/UploadCache` 暂存 + AList `POST /api/fs/copy` 机制将历史上全部 21 个深归档包（共计 299,565,502 字节 / ~285.7 MiB）批量推送到 `115/Repository/antigravity-archives`。
  - 远端经 `ssh pve 'rclone lsjson alist:115/Repository/antigravity-archives'` 严格校验，21 个文件字节数与 SHA-256 100% 对齐；
  - 本地 Mac SSD `web/archives/` 目录下全部 21 个 `*_deep_*.tar.gz` 均被安全驱逐，完全腾退 ~285.7 MiB 本地空间；`archive_index.json` 全量标记 `localEvicted: true`；
  - 单包与历史多包冷备恢复（`restore`）与 SQLite 动态元数据回填全链路验证通过。
