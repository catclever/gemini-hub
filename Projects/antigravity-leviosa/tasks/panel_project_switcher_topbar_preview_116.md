---
id: panel_project_switcher_topbar_preview_116
title: Support quick project switching in Kanban panel with temporary topbar theme
  preview and auto-restore on close
status: completed
completed_at: 2026-12-20T16:05:45.133Z
priority: medium
tags:
- panel
- topbar
- project-switcher
- ui
session: conversation://4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

# Support quick project switching in Kanban panel with temporary topbar theme preview and auto-restore on close

## 任务目标与背景
在任务看板顶部新增轻量项目切换器（默认打开当前激活会话所属项目），支持直接切换查看其他项目的任务列表并临时将顶栏切换为该项目的主题色；当关闭看板（含点击图标收起、跳转对话、在新会话启动任务）时，自动清除顶栏预览覆写并还原为当前激活会话所属项目的顶栏颜色。

涉及模块（Execution Workspace: /Users/kael/Library/Services/taichi/apps/com.google.antigravity）：
1. worker/pm_dashboard_api.js：新增 action=list_projects 扫描 ~/.gemini/Projects/*/tasks，返回项目名与 themeColor（及任务计数）。
2. web/topbar_color.js：新增 setTopbarPreviewProject(projectName | null) 预览覆写接口，支持 checkAndSync() 与 syncSplitPaneTitlebars() 在预览期锁定临时主题色，并在清除时立即按当前激活会话恢复原顶栏颜色。
3. web/panel_inject.js：新增面板内项目切换器（带主题色圆点与返回当前项目按钮），打开面板时默认重置为当前激活会话项目，切换项目时同步更新面板任务与顶栏预览色，关闭面板时清除预览覆写。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（待用户实机界面验收）
- **质量与功能验证 (Quality & Functional Verification)**:
  - `node --check` 检查 `worker/pm_dashboard_api_task_116.js`、`web/topbar_color_task_116.js`、`web/panel_inject_task_116.js` 全部通过（Exit Code 0）。
  - `node /Users/kael/.gemini/antigravity/brain/4282f618-0b6a-49c7-a16e-c9884bc4f2c4/scratch/test_panel_project_switcher_116.mjs` 沙盒单测通过（Exit Code 0）：覆盖 `list_projects` 扫描与主题色返回、`setTopbarPreviewProject` 预览锁定与 `null` 恢复（含无项目会话清除）。
- **交付与环境流向 (Delivery & Environment Trace)**:
  - `merger` 已备份 `.bak.js` 并合入至 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity`（`worker/pm_dashboard_api.js`、`web/topbar_color.js`、`web/panel_inject.js`）；Git 版本库 `/Users/kael/Projects/antigravity-leviosa` 暂未同步。
