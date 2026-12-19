---
id: sidebar_filter_row_kebab_menu_archive_delete_129
title: 筛选与折叠展开对话行改用三点菜单并支持收藏归档删除
status: completed
priority: medium
tags:
- sidebar
- ux
- archive
- delete
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 筛选与折叠展开对话行改用三点菜单并支持收藏归档删除

## 任务目标与背景
将侧边栏单项目筛选列表 (#leviosa-filtered-list) 与隐藏项目展开列表 (#leviosa-hidden-proj-layer) 中的对话行外露操作按钮统一收拢为单个“三点 (⋮)”菜单：
1. 行内不再默认外露书签/归档按钮，悬浮右侧仅显示单个 `⋮` (More options) 按钮；
2. 点击 `⋮` 在 `document.body` 下弹出 `position: fixed` 玻璃态浮层菜单（避开虚拟滚动 overflow 剪裁，避开 className 中使用 sidebar 关键词），包含：收藏/取消收藏 (Collect/Uncollect)、归档 (Archive)、分割线 + 删除 (Delete，红色警示)；
3. 归档动作主路径调用 `conversation_history_api?action=archive`（写入 `sessionArchivedIds` 并派发 `leviosa:collection-changed`），若原生侧边栏 DOM 中恰好挂载了对应行则顺带联动触发原生归档；
4. 删除动作保留与 History 面板一致的 `window.confirm` 二次确认，确认后调用 `conversation_history_api?action=delete`（触发 `clean --deep --purge-parent` 深层备份卸载后清理 SQLite），写入 `sessionArchivedIds` 并派发 `leviosa:collection-changed` (`reason: 'delete'`)。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check web/sidebar_project_filter.js` 与 `test_row_kebab_129.mjs`（`7 passed, 0 failed`）全部通过；CDP 实机验证确认悬浮仅露出单一 `⋮` 按钮、点击弹出横向紧凑三图标操作条（`86×32`，`flexDirection: row`，含收藏/归档/删除 `24×24` 按钮）。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `6a0bac9`（`main -> origin/main`：`3f6e5fb..6a0bac9`）。
