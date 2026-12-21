---
id: env_panel_enlarge_layout_140
title: 放大并舒展服务环境面板布局与间距
status: completed
priority: medium
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 放大并舒展服务环境面板布局与间距

## 变更概述
放大并舒展 `#leviosa-env-panel` 面板视觉比例：宽度 324px -> 440px，最小高度 220px，贴齐侧边栏左边缘 (left: 12px)，圆角/留白/字号/操作按钮全面升级（行内操作按钮 21px -> 28px，服务名 11.5px -> 13px，标题 12.5px -> 14px）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 热重载并展开面板实测：`width: 440px`, `height: 222px`, `left: 12px`, `bottom: 775px`, `.lep-bg-layer` 1:1 视口切片坐标自动更新为 `top: -554px; left: -13px`。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
