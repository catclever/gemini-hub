---
id: kanban_session_jump_and_safe_gc_074
title: 看板单向跳转会话、当前会话卡片高亮（Spotlight）与引用计数安全 GC
status: completed
priority: high
tags:
- kanban
- navigation
- spotlight
- gc
session: 1ab73359-70e1-46ec-8100-c6dfcc26c55a
---

# 看板单向跳转会话、当前会话卡片高亮（Spotlight）与引用计数安全 GC

## 目标文件（仅在执行库 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity` 操作）
- `worker/pm_dashboard_api.js`
- `web/panel_inject.js`

## 核心需求与验收标准
1. **`pm_dashboard_api.js` 会话元数据联查与安全结单 GC**：
   - `get_tasks` 解析任务 YAML 的 `session` 字段，批量联查 `conversation_summaries.db` 与 `web/archives/archive_index.json`，返回 `session` 及 `sessionInfo`（`existsInDb`, `archived`, `deepArchived`, `localEvicted`, `sessionTitle`）；
   - `complete_task` 结单时：① 立即按任务粒度安全清理本地（及可选 PVE）`/tmp` 下专属的 `descartes_<stem>.log`、`remote_<stem>.log`、`remote_<stem>.stdin`、`<stem>.signal`；② 引入**会话任务引用计数锁**：检查当前项目 `tasks/` 下是否还有其他 `active` / `in_progress` / `in_review` 任务绑定同一个 `session`，若有则跳过 Subagent 清理防止并行误伤；仅当引用计数归零且主会话非运行态时，才调用 `clean_subagents.py --session <uuid> --min-age-hours 0 --quiet` 并清理 SQLite 子代理记录。
2. **`panel_inject.js` 单向跳转与当前会话 Spotlight 高亮**：
   - 从 `window.location.pathname` 提取当前打开的会话 UUID；
   - 匹配当前会话的卡片在所在列自动置顶，赋予发光高亮边框与 `📍 当前对话` 徽章；
   - 其他绑定了存活/浅归档会话的卡片显示 `💬 跳转对话`（或 `📦 跳转归档`）按钮，通过 `window.__TSR_ROUTER__.navigate({ to: '/c/' + uuid })`（及安全 SPA 降级，严禁 `window.location.href`）无刷新跳转并自动收起看板；若已深归档则展示 `☁️ 已冷备` 静态胶囊。

## 关联知识库参考
- `kb/dom-manipulation.md`
- `kb/graveyard/kb-trigger-silent-crash-and-clipping.md`
- `kb/graveyard/electron_cross_port_navigation_and_ls_killing.md`

## 验证结论
- **质量验证 (Quality Verification)**:
  - 执行 `node --check worker/pm_dashboard_api.js` 与 `node --check web/panel_inject.js` 语法检查均通过 (Exit Code 0)。
  - 运行隔离沙盒集成测试 (`verify_task_074.mjs`) 覆盖全部 6 个核心场景并通过：
    1. `get_tasks` 批量聚合 SQLite `conversation_summaries`/`conversations_fts` 与 `archive_index.json`，准确生成 `sessionInfo` (`existsInDb`, `archived`, `deepArchived`, `localEvicted`, `sessionTitle`)；
    2. 兄弟任务活跃保护：当同 `session` 下仍有其他 `active` / `in_review` 任务时，`complete_task` 仅清理当前任务词干 `/tmp` 派发日志（`descartes_<stem>.log` / `remote_<stem>.log` / `<stem>.signal`），安全跳过 Subagent GC (`reason: sibling_active_tasks`)；
    3. 主会话运行中保护：当父会话 `status === 'CASCADE_RUN_STATUS_RUNNING'` 时安全跳过 Subagent GC (`reason: parent_session_running`)；
    4. 引用计数归零且父会话空闲时：清理空闲 Subagent SQLite 记录并触发 `clean_subagents.py --session <uuid> --min-age-hours 0 --quiet`，且绝不误触发主会话浅归档；
    5. 当前打开会话聚光灯 (`📍 当前对话` 天蓝微光边框 + 三栏内部置顶排序) 与单向跳转按钮 (`💬 跳转对话` / `📦 跳转归档` / `☁️ 已冷备`) 渲染验证通过；
    6. `window.leviosaJumpToSession` 严格走 `window.__TSR_ROUTER__.navigate({ to: '/c/' + id })` 四级 SPA 降级链路，不触碰 `window.location.href`。
- **交付留痕 (Delivery Trace)**:
  - 已由 `merger` 子代理创建备份 (`pm_dashboard_api.bak.js`, `panel_inject.bak.js`) 并合入运行态目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/{worker/pm_dashboard_api.js,web/panel_inject.js}`，待用户前端面板验收。
