---
id: kanban_cold_restore_sync_and_completed_drawer_110
title: 修复看板冷恢复状态滞后、区分本地/云端冷备胶囊并默认收起 Completed 列已归档会话任务
status: in_review
priority: high
tags:
- kanban
- ui
- archive
- bugfix
session: conversation://2331f940-6b95-476a-9310-481336e0f96d
---

## 目标文件（仅在执行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 操作）
- `worker/pm_dashboard_api.js`
- `web/panel_inject.js`

## 核心需求与验收标准
1. **`worker/pm_dashboard_api.js` 修复冷恢复后 `deepArchived` 状态滞后与大小写查表**：
   - 在 `action === 'get_tasks'` 中，扫描 `path.join(workspaceRoot, 'conversations')`（`.db` / `.pb`）与 `path.join(cliRoot, 'conversations')`（`.db`，其中 `cliRoot = process.env.AGY_CLI_ROOT || path.join(os.homedir(), '.gemini', 'antigravity-cli')`）建立 `localConvSet`（纯 `readdirSync`，严禁以非 `immutable=1` 模式打开单个 `.db` 污染 `-shm` mtime）。
   - 对 `archive_index.json` 建立小写 UUID key 映射表（`archiveIndexLowerMap`）。
   - 计算 `hasLocalData = !convDirScanned || localConvSet.has(t.session)`，以及 `isRestoredOrLive = Boolean(dbRow) && hasLocalData`。
   - 仅当 `archiveEntry && archiveEntry.deepArchive && !isRestoredOrLive` 时才令 `deepArchived: true`（同时将 `existsInDb` 收口为 `Boolean(dbRow) && (hasLocalData || !(archiveEntry && archiveEntry.deepArchive))`），从而让已冷恢复至本地的会话恢复显示可跳转按钮，而仅有僵尸 SQLite 行、无本地数据的冷备条目仍显示冷备。
2. **`web/panel_inject.js` 区分本地/云端冷备徽章并仅对 `Completed` 列已归档会话任务默认收起**：
   - 当 `t.sessionInfo?.deepArchived` 为真时，根据 `t.sessionInfo.localEvicted` 区分展示纯静态胶囊（无点击恢复）：
     - `localEvicted === true` → `☁️ 云端冷备`（`title="关联会话已深归档至云端: ..."`）
     - `localEvicted === false` → `📦 本地冷备`（`title="关联会话已深归档至本地压缩包: ..."`）
   - 仅对 **`Completed` 列**（`Backlog` 和 `Active` 列不折叠）进行拆分：将满足 `!isCurrentSessionTask(t) && Boolean(t.sessionInfo?.archived || t.sessionInfo?.deepArchived)` 的任务归入列底部默认收起的抽屉（极简分割线样式如 `已归档会话任务 (N)`，点击可展开/收起，且面板重绘时保留当次展开状态）；当前对话 Spotlight、活跃会话及无 `session` 的已完成任务保留在主区域直接展示。
   - 严格遵守 `kb/dom-manipulation.md` ES Module Strict Mode（所有局部变量必须 `const`/`let` 声明）与持久化单例约束。

## 关联知识库参考
- `/Users/kael/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md`
- `/Users/kael/.gemini/Projects/antigravity-leviosa/kb/antigravity_db_storage_and_pruning_spec.md`

## 验证结论
- **质量与功能验证 (Quality & Functional Verification)**:
  - `node --check` 校验 `worker/pm_dashboard_api` 与 `web/panel_inject` 草案均通过（Exit code `0`）。
  - `node --test /Users/kael/.gemini/antigravity/brain/dd821fd5-3abe-4eb5-bc09-066b29cf3722/scratch/test_kanban_cold_restore_110.mjs`（Node `v26.14.0`，隔离临时目录 + SQLite + Strict Mode 模拟 DOM）：Exit code `0`，**2 passed, 0 failed, 0 skipped**（覆盖冷备/冷恢复/僵尸 SQLite 行/CLI 分库/大小写混合 `archive_index.json` 联查，以及 Strict Mode、`📦 本地冷备` vs `☁️ 云端冷备` 区分、仅 `Completed` 列已归档会话默认收起抽屉与展开切换）。
  - 合入后通过 `?nocache=1` 刷新 `127.0.0.1:9216` Taichi Worker 缓存并实测 `get_tasks&project=antigravity-leviosa`：`success: true, total: 123, withSessionInfo: 110, archived: 38, deepArchived: 0, localEvicted: 0`。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - 已由 `merger` 备份并合入运行库 `worker/pm_dashboard_api.js` 与 `web/panel_inject.js`。
  - 已由 `ops` 同步至 Git 仓库 `/Users/kael/Projects/antigravity-leviosa/`（`diff -u` 字节一致）；暂未 `commit`/`push`，待用户刷新客户端验收界面。
