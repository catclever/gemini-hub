---
id: collection_panel_hidden_favorites_drawer_130
title: 收藏列表支持隐藏收藏（不计入角标且默认收起于分割线下方）
status: completed
priority: medium
tags:
- collections
- ux
- worker
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 收藏列表支持隐藏收藏（不计入角标且默认收起于分割线下方）

## 任务目标与背景
在收藏列表 (#leviosa-collection-panel) 增加“隐藏收藏”按钮与默认收起的下置分组，用于长期收集对话：
1. 后端 (`worker/conversation_collections_api.js`)：favorites 条目支持 `hidden: true` 持久化（保留自动归档豁免与侧边栏 Pin/隐藏联动），新增 `action=set_favorite_hidden` 原子切换，`action=list` 返回 `hidden` 字段；
2. 计数规则 (`web/collection_panel.js` & `web/history_view.js`)：顶部书签角标 (`#leviosa-collection-badge`) 与面板数量胶囊 (`#lcp-count-pill`) 仅统计未隐藏的收藏数，`getCollectedIdsSet()` 仍返回全集以维持侧边栏隐藏和自动归档豁免；
3. 列表交互 (`web/collection_panel.js`)：每条 `.lcp-item` 右侧（移出按钮旁）增加“隐藏 / 取消隐藏”按钮；隐藏项集中展示在列表下方，带一条可点击展开/收起的极简分割线，默认收起。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check web/collection_panel.js` 与 `test_hidden_favorites_130.mjs`（`ALL_TASK_130_TESTS_PASSED`）全部通过；CDP 实机往返验证确认隐藏收藏保持侧边栏隐藏/自动归档豁免，角标 `#leviosa-collection-badge` 与 `#lcp-count-pill` 不计入隐藏项，下置分割线稳定显示极简文案 `hidden` 且默认收起。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `6a0bac9`（`main -> origin/main`：`3f6e5fb..6a0bac9`）。
