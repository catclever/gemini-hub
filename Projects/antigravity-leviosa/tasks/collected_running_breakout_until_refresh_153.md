---
id: collected_running_breakout_until_refresh_153
title: 收藏对话（含Hidden）在 running 时临时显示直至刷新再收起
status: completed
priority: medium
tags:
- collections
- sidebar
- ux
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 收藏对话（含Hidden）在 running 时临时显示直至刷新再收起

## 任务目标与背景
允许正在运行的收藏对话（含 Hidden 隐藏收藏）在侧边栏对话列表中临时显现，并采用会话级锁定（一旦 running 便保持显示，直到下次刷新页面再收起）：
1. `web/collection_panel.js`：新增纯内存 `sessionRunningCollectedIds` Set（不落盘、刷新清空），检测原生行 `[data-testid="status-loading-spinner"]` 或 Redux `isRunning` 状态后以等值守卫设置 `data-leviosa-collection-running="true"`，并在隐藏 CSS 规则中豁免 `:not([data-leviosa-collection-running="true"])`；暴露 `getSessionRunningCollectedIds` 与 `syncSidebarRowsVisibility`；
2. `web/sidebar_project_filter.js`：`computeEmbeddedReflowLayout` 中 `collectedSet.has(convo.id)` 分支增加 `|| convo.isRunning || breakoutInputSet.has(convo.id)` 放行，DOM 收集与布局测量排除 `[data-leviosa-collection-running="true"]`，监听 `data-leviosa-collection-running` 属性变更并在 Redux 变化时联动 `syncSidebarRowsVisibility()`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check` 通过；`test_running_collected_153.mjs`（**4/4 全部通过**，含 `Pinned` 折叠态下自动展开一次、尊重手动收起、未 Pin 不误展开、刷新空闲不展开）、`#152`（`ALL_TASK_152_TESTS_PASSED`）与 `#130`（`ALL_TASK_130_TESTS_PASSED`）回归均通过；经用户实机确认 running 收藏对话可正常弹出显示。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `48206d5`（`main -> origin/main`：`1fc316e..48206d5`，同步中一并包含了运行环境已生效的 `#148` 混合行高对齐修复）。
