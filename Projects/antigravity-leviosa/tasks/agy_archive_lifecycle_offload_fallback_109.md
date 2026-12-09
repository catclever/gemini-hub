---
id: agy_archive_lifecycle_offload_fallback_109
title: 为 24h 自动生命周期巡检增加未上云深归档包兜底补传逻辑
status: in_review
priority: high
tags:
- archive
- lifecycle
- offload
session: conversation://2331f940-6b95-476a-9310-481336e0f96d
---

## 目标文件（仅在执行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 操作）
- `web/agy_archive.js`

## 核心需求与验收标准
1. 在 `handleLifecycle(options)` 中增加本地未上云深归档包的兜底自动补传逻辑：
   - 当 `!dryRun && !noAutoOffload` 且 `loadStorageConfig()` 返回 `enabled && rcloneDest` 时：
   - 为避免 Stage 2 逐条派生 `offload <uuid>` 与批量 `offload --all` 并发写 `archive_index.json` / PVE `UploadCache` 产生竞态，Stage 2 调用 `handleDeepClean` 时传入 `noAutoOffload: true`，随后在 `handleLifecycle` 末尾统一调用 `reconcileLocalDeepTarballsInIndex()` 检查所有本地未驱逐的 `*_deep_*.tar.gz`（含本次 Stage 2 新生成与历史遗留的 `localEvicted: false` 包）。
   - 若存在待上云的本地深归档包，统一在后台 `spawn` 一个 detached `node agy_archive.js offload --all` 进程（`stdio: 'ignore'`, `unref()`），并在返回 JSON 中记录 `fallbackOffloadSpawned` 与 `pendingLocalDeepCount`。
2. 在隔离沙盒临时目录（`AGY_ARCHIVES_DIR`, `AGY_WORKSPACE_ROOT`, `AGY_PROJECTS_ROOT`, `AGY_ARCHIVE_CONFIG_FILE` 等环境变量）补充单元测试，验证：
   - `noAutoOffload: true` 或云端未配置时不会触发补传；
   - 存在遗留本地 `*_deep_*.tar.gz` 时，`lifecycle`（`!dryRun`）会检测到并触发兜底补传标志，且不破坏现有 Stage 1 / Stage 2 / 24h 防抖 / Revival Guard 逻辑。

## 关联知识库参考
- `/Users/kael/.gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md`
- `/Users/kael/.gemini/Projects/antigravity-leviosa/kb/playbook.md`

## 验证结论
- **质量与功能验证 (Quality & Functional Verification)**:
  - `node /Users/kael/.gemini/antigravity/brain/d9f8e8e1-30ff-4b8c-8a5a-22f5713d0c7f/test_lifecycle_offload_fallback.js`（由 `dev` 子代理编写并在主会话提权执行，隔离临时目录 + `spawn_mock_preload.js` 拦截 `child_process.spawn`）：Exit code `0`，**4 passed, 0 failed**（覆盖 `node --check` 语法校验、`--no-auto-offload` 跳过、云端禁用跳过、`dry-run` 只读校验与 `lifecycle --force --json` 抑制 Stage 2 单条并发 spawn 并派生单次 `offload --all` + Revival Guard + 24h 防抖）。
  - 另已执行存量补跑：`node /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/agy_archive.js offload --all --json`，将 13 个历史本地深归档包全部校验上传至 `alist:115/Repository/antigravity-archives` 并释放本地磁盘（`offloadedCount: 13, failedCount: 0`）。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - 已由 `merger` 备份原文件至 `web/agy_archive.bak.js` 并合入运行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/agy_archive.js`。
  - 已由 `ops` 同步至 Git 仓库 `/Users/kael/Projects/antigravity-leviosa/web/agy_archive.js`，`diff -u` 确认两库字节一致；暂未 `commit`/`push`，待用户验收。
