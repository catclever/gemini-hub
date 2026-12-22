---
id: env_panel_refine_font_and_drawer_focus_141
title: 微调服务面板尺寸字号并在展开已注册服务时隐藏运行中列表
status: completed
priority: medium
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 微调服务面板尺寸字号并在展开已注册服务时隐藏运行中列表

## 变更概述
微调 `#leviosa-env-panel` 面板：宽度 440px -> 480px、最小高度 220px -> 260px；缩小服务项文字字号（服务名 13px -> 11.5px、分组标题 11.5px -> 10.5px、目标徽标 10px -> 9px、端口链接 10.5px -> 10px）；展开「已注册服务」抽屉时隐藏 `#lep-body` 与 `#lep-batch-row`，仅聚焦展示已注册服务列表。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 实机热重载校验：`width: 480px`, `height: 260px`；展开「已注册服务」后 `bodyDisplay: "none"`, `batchDisplay: "none"`, `drawerDisplay: "flex"`, `footerExpanded: true`；收起后恢复 `bodyDisplay: "flex"`。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
