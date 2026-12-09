---
id: project_mcp_isolation_tab_091
title: 在项目权限面板集成项目级 MCP 服务隔离 Tab 与默认常驻/按需策略引擎
status: completed
priority: high
tags:
- mcp
- permissions
- ui
session: conversation://db273214-c6ad-4331-b17c-79483bd5d485
---

# 在项目权限面板集成项目级 MCP 服务隔离 Tab 与默认常驻/按需策略引擎

## 任务目标与背景
在项目权限面板（Topbar 悬浮窗与 Project Settings 卡片）新增「🔌 MCP 服务隔离」Tab，基于全局 MCP 池 + 项目级 permissionGrants.deny (`mcp(<server>/*)`) 与 ~/.gemini/antigravity/project_mcp.json 实现零工作区文件的多目录与并发子代理共享硬隔离，支持按项目开关及「📌 默认常驻 / ⚡ 默认按需」全局默认策略切换。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：`node --check` 零语法错误；复用 `dev` 沙盒单测 `node /Users/kael/.gemini/antigravity/brain/e7e49a6d-4607-45fa-979c-495d3b232d19/scratch/test_project_mcp.js`（`6/6 suites passed`，覆盖冷启动发现、`gemini-api_gemini-api-docs` 连字符前缀防重、`sync_mcp_servers` 存量孤儿清理、`⚡ 默认按需` 多目录项目自动注入 `mcp(<server>/*)` 且不误触 `enabled`、项目级覆盖与重置、Tab 1 保存正交防覆盖）；CDP 实机重载（`CDP:9222`）与 DOM 巡检确认顶栏 `🛡️` 按钮文案显示 `MCP 服务: 5/5 可用`，`🔌 MCP 服务隔离` Tab 精确渲染 5 个真实 MCP 服务（`gemini-api_gemini-api-docs`, `kanban-task-manager`, `knowledge-manager`, `science_biomolecular_structure_viewer_mcp`, `test-notify`）且弹窗正常收起。
2. **交付与环境流向**：已合入本地 Taichi 执行工作区 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/`（`worker/project_permissions_api.js`、`web/project_permissions.js`，原文件已备份 `.bak.js`），Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 保持零改动待验收后同步。
