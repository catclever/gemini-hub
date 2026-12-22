---
id: env_panel_inline_project_pill_142
title: 将服务面板项目分组改为服务名后内联项目胶囊
status: completed
priority: medium
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 将服务面板项目分组改为服务名后内联项目胶囊

## 变更概述
将服务面板中的项目名从分组标题改为服务名后的内联胶囊（`.lep-proj-pill`），去除 `.lep-group-header` 节省纵向空间，并将项目主题色圆点与淡色边框/底色同步至胶囊。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 实机校验：`groupHeaderCount: 0`，`pillText: "psy_garden"`，`dotBg: "rgb(125, 90, 80)"`，`pillBorder` 同步混色，单行展示 `PVE 运行中环境 psy_garden PVE 📌 🐱 ↻ ⏹`。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
