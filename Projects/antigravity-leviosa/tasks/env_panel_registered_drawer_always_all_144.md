---
id: env_panel_registered_drawer_always_all_144
title: 已注册服务抽屉固定展示全部项目不区分当前/全部Tab
status: completed
priority: medium
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 已注册服务抽屉固定展示全部项目不区分当前/全部Tab

## 变更概述
将底部「已注册服务」计数与展开列表固定为全局 `scope: 'all'`（不随「当前 / 全部」Tab 切换过滤），且在展开态点击「当前 / 全部」Tab 时自动收起抽屉并切回对应主列表。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 热重载实测：展开「已注册服务」后 `bodyDisp: "none"`, `drawerDisp: "flex"`；在展开态点击「全部」Tab 后自动收起抽屉并恢复主列表 (`bodyDisp: "flex"`, `drawerDisp: "none"`)。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
