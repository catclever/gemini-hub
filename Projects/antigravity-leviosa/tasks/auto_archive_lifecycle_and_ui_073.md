---
id: auto_archive_lifecycle_and_ui_073
title: 双阶 30 天自动归档状态机、前端 24h 防抖巡检与历史面板冷备管理 UI
status: completed
priority: high
tags:
- archive
- lifecycle
- frontend
- ui
session: 1ab73359-70e1-46ec-8100-c6dfcc26c55a
---

# 双阶 30 天自动归档状态机、前端 24h 防抖巡检与历史面板冷备管理 UI

## 依赖关系
依赖 `#072`（`archive_cascading_purge_and_cloud_072`）完成合并后顺序执行。

## 目标文件（仅在执行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 操作）
- `web/agy_archive.js` / `worker/conversation_history_api.js`（新增 `auto_lifecycle` 与冷备列表融合）
- `web/archive_hook.js`（客户端启动后延迟 24h 防抖静默触发 `auto_lifecycle`）
- `web/history_view.js`（历史大厅展示冷备归档条目、`☁️ 115` 徽章、一键拉回恢复按钮及手动生命周期巡检按钮）

## 核心需求与验收标准
1. **阶段一（活跃闲置 > 30 天 → 自动浅归档）**：扫描 `archived == 0` 且非运行态的主会话，豁免绑定了任何 `active` / `in_review` 看板任务的会话，自动打包浅归档并置 `conversations_fts.archived = 1`。
2. **阶段二（浅归档静默 > 30 天 → 自动深归档并上云）**：满足 `conversations_fts.archived == 1` 且 `now - max(latestShallow.timestamp, cs.last_modified_time) > 30 天`（且无活跃看板任务锁），自动执行 `clean --deep --purge-parent` 并卸载至 `alist:115/Repository/antigravity-archives`。
3. **前端防抖与历史大厅联动**：客户端启动每日最多静默巡检 1 次；历史大厅支持查看已深归档冷备会话（合并 `archive_index.json` 中已从 SQLite 移除的记录）、按需拉回恢复与手动触发巡检。

## 关联知识库参考
- `kb/dom-manipulation.md`
- `kb/graveyard/electron_cross_port_navigation_and_ls_killing.md`

## 验证结论
- **质量验证 (Quality Verification)**:
  - 执行语法与严格模式解析校验：`node --check` 对 `web/agy_archive.js`、`worker/conversation_history_api.js`、`web/archive_hook.js`、`web/history_view.js` 全部通过 (Exit Code 0)，并实测 `sqlite3 -json` 对含 `BLOB` 列 (`raw_summary`) 序列化返回 0 异常。
  - 运行全链路隔离沙盒验证 (`node test_task_073.mjs`)，6 组测试全部通过：
    1. **Stage 1 (>30d 活跃 -> 浅归档)**：Dry-run 零副作用精准识别候选集；正式执行写入 `conversations_fts.archived = '1'`、压缩清理 `.system_generated`/`scratch` 并记录 `lastShallowAt`；运行中会话 (`CASCADE_RUN_STATUS_RUNNING`) 与绑定 `active`/`in_review` 看板任务的会话被精准豁免 (`lockedSkipped`)。
    2. **Stage 2 (>30d 浅归档 -> 深归档上云 + 复活防御)**：仅评估本轮运行前已处于 `archived == '1'` 且 `now - Math.max(lastModMs, latestShallowMs) > 30d` 的会话；刚浅归档 (<30d) 或已被用户恢复活跃 (`archived == '0'`) 的会话均安全豁免；命中会话完成 `sqliteMeta` 快照、子代理与 `/tmp` 日志级联清理并卸载至 `alist:115`。
    3. **双端 24h 防抖**：服务端独立写入 `lifecycle_meta.json`（不污染 `archive_index.json` 的 UUID 键空间），24h 内重复触发自动跳过 (`reason: debounced_24h`)，`--force` 支持手动强制巡检；前端 `archive_hook.js` 启动后延迟 10s 配合 `localStorage` (`leviosa_last_auto_lifecycle_ts`) 静默防抖调用。
    4. **历史大厅冷备融合与 SQLite 自动回填恢复**：`conversation_history_api.js?action=list` 在 SQLite 无归档记录时仍能融合展示 `archive_index.json` 中的 `☁️ 115` 冷备会话；点击 `restore_deep` 从 `alist:115` 拉回校验 SHA-256 解压后，通过 `PRAGMA table_info` 动态回填 `conversation_summaries` 与 `conversations_fts` (`archived = '0'`、刷新 30 天计时器)，使冷备会话无需重启即可在前端直接打开。
    5. **前端 DOM 与严格模式运行验证**：`history_view.js` 顶部 `Auto Archive` 按钮（Dry-Run 预览 -> 确认执行）与冷备行拦截恢复渲染均通过 ESM 严格模式运行时验证。
- **交付留痕 (Delivery Trace)**:
  - 已由 `merger` 子代理创建 `.bak.js` 备份并合入 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/{web/agy_archive.js,worker/conversation_history_api.js,web/archive_hook.js,web/history_view.js}`。
