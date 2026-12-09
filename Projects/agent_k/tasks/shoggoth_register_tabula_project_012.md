---
id: shoggoth_register_tabula_project_012
title: Register apps/tabula in Shoggoth project switcher & spec.json writeback
status: backlog
priority: low
tags:
- shoggoth
- tabula
- ide-integration
session: null
---

## 背景与定位 (Handoff Context)
在已完成 `apps/tabula`（`009`）与 `spec.json` 的基础上，将 `apps/tabula` 接入 `@agent-k/shoggoth` 可视化 IDE 的项目切换器与写回链路，使其可在 Shoggoth 界面中直接下拉选中、启动预览并拖拽修改 `apps/tabula/spec.json`。
来源上下文：在分析并交付 Tabula 展示层（`006`–`009`）时确认 `shoggoth` 已有项目选择器与 `?port=` 外部端口挂载，但选项及写回路径仍硬编码为 `demo-app` 与 `talk-with-repo`。

## 具体修改坐标
1. `shoggoth/src/components/IdeShell.tsx`（约 L58-L65）：
   - 在项目 `<select>` 下拉框中补充 `<option value="tabula">apps/tabula</option>`（或改为基于 `apps/*/spec.json` / `apps/*/package.json` 的动态扫描列表）。
2. `shoggoth/src/App.tsx`（约 L50-L85 & L148-L168）：
   - 将写回路径判定从 `projectName === 'talk-with-repo'` 泛化为根据项目是否使用根目录 `spec.json`（或显式匹配 `tabula`、`talk-with-repo`），写回 `apps/${projectName}/spec.json` 时保留 `AppSpecSchema` 顶层 `{ name, version, pages: [pageSpec] }` 结构与 `canvas.scale`/`opacity` 字段。
3. 可选增强：`shoggoth/src/hooks/useBackendConnection.ts` 支持从 URL query 读取 `?project=tabula&port=5179`，避免外部端口模式仍默认加载 `demo-app` 的页面骨架。

## 验收标准
- 在 `shoggoth` 中选择 `apps/tabula` 并点击 `RUN`（或带 `?project=tabula&port=5179` 打开）可正确渲染 `apps/tabula/spec.json` 的组件叠层。
- 拖拽任一区域或棋盘后，`apps/tabula/spec.json` 正确更新 `canvas` 相对坐标且 `Tabula` 预览 iframe 热同步位置。
- `shoggoth` `npm run build` / `tsc` 通过，无 React 18/19 JSX 类型冲突。
