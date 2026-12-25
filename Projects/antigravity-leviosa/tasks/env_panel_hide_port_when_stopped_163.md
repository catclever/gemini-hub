---
id: env_panel_hide_port_when_stopped_163
title: 未启动服务隐藏端口号仅运行中展示
status: completed
priority: low
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 未启动服务隐藏端口号仅运行中展示

## 变更概述
优化服务环境面板端口显示规则：在 `renderServiceRowHtml()` 中仅当 `svc.running === true` 时展示端口/链接（`.lep-port-link` / `.lep-port-text`），未启动（stopped/exited/unreachable）服务不展示端口号。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 热重载实测：运行中服务 `舞台预览` 展示 `:18090` (`hasPort: true`)；未启动服务（`工作台端口转发`、`Tabula 桌游前端 (Vite)`、`Tabula Amber 牌桌后端`）均隐藏端口号 (`hasPort: false`)。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
