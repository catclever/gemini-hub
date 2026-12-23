---
id: collection_panel_favorite_single_tag_152
title: 收藏夹卡片支持单标签标记（预设待验证与自定义输入）
status: completed
priority: medium
tags:
- collections
- ux
- worker
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 收藏夹卡片支持单标签标记（预设待验证与自定义输入）

## 任务目标与背景
为收藏夹 (#leviosa-collection-panel) 每张收藏卡片增加极简单标签标记能力：
1. 后端 (`worker/conversation_collections_api.js`)：`favorites` 条目支持可选单字符串字段 `tag`（空值不落盘，兼容历史记录与自动归档豁免），新增 `action=set_favorite_tag` 原子更新接口，`action=list` 返回 `tag`，`action=add`/`save` 保留已有 `tag`；
2. 前端 (`web/collection_panel.js`)：每张 `.lcp-item` 右侧悬浮操作区增加标签按钮 (`[data-lcp-edit-tag]`)，点击在 `document.body` 弹出紧凑 `position: fixed` 浮层（预设仅一个 `待验证` + 自定义文本输入框回车保存 + 有值时可清除），卡片元信息行渲染 `.lcp-pill-tag` 彩色胶囊，搜索框同步支持匹配 `tag`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check` 全部通过；`test_favorite_tag_152.mjs`（`ALL_TASK_152_TESTS_PASSED`）与既有 `test_hidden_favorites_130.mjs` 回归（`ALL_TASK_130_TESTS_PASSED`）全部通过；CDP 实机往返校验确认弹窗仅含 `["待验证"]` 预设与自定义输入框，点选后卡片渲染 `.lcp-pill-tag.is-verify` 且 `conversation_collections_api?action=list` 持久化返回 `tag: "待验证"`，清空后返回 `""`。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `1fc316e`（`main -> origin/main`）。
