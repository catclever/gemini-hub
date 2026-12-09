---
id: fix_kanban_btn_app_region_no_drag_069
title: 修复系统更新后顶栏拖拽区域覆盖导致任务看板按钮无法点击问题
status: completed
priority: high
tags:
- ui
- kanban
- bugfix
- electron
session: 4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

# 修复系统更新后顶栏拖拽区域覆盖导致任务看板按钮无法点击问题

## 变更概述
修复 Antigravity 系统更新后顶栏拖拽区域重构导致任务看板入口按钮无法响应鼠标点击的问题。在 CSS 与 DOM 层面显式注入 -webkit-app-region: no-drag !important 与 pointer-events 隔离，根除 Electron 顶栏原生拖拽手势对注入按钮的鼠标事件吞噬。

## 验证结论
- [x] 核心逻辑已实现并通过验证
