---
id: extract_modular_workspace_engine_capability_013
title: 提取通用自由工作台与多级父子嵌套布局能力（待确认使用手感）
status: backlog
priority: medium
tags:
- reusable-capability
- workspace-engine
- tentacles
- nested-layout
- needs-ux-confirmation
session: null
---

## 任务目标与背景
将 `apps/botanist-studio` 中验证并打磨出的「独立运行时自由工作台 + 父子作用域嵌套画布」能力抽离沉淀为 `agent_k` 通用模块（归入 `@agent-k/tentacles` 或独立 `libs/*` 能力包），供后续所有 `agent_k` 应用（如工作台、桌面沙盒等）零重复代码直接复用。

- **前置门禁（需要用户具体确认使用手感）**：当前处于 **等待公主试用 `apps/botanist-studio` 实物并确认交互手感** 阶段，在收到明确手感反馈与确认结论前暂不启动抽取重构。
- **来源会话**：由 `conversation://c468a85d-fdba-4b6b-bb4c-bc78726e5a57`（关联任务 `botanist_studio_modular_workspace_app_010`）在实际落地双模式画布与父框内受限子画布后沉淀立项。

---

## 拟抽取的通用能力范围
1. **运行时双模式工作台壳（不依赖 `shoggoth` iframe）**：
   - `🔒 锁定使用` / `✋ 手动布局` 模式切换与拦截层；
   - 原子组件注册表与显隐管理、Dock 工具栏、场景预设切换、`localStorage` / 远端持久化适配器、以及基于 `AppSpecSchema` 的 `workspace.json` 导入/导出。
2. **相对物理锚定编辑器**：
   - 基于 `@agent-k/core` `LayoutResolver` + `inverseKinematics` 的拖拽/缩放写回与 `c.canvas` 原子同步；
   - 可视化锚定连线、`wouldCreateAnchorCycle` 环路检测、`zIndex` 置顶置底。
3. **父子作用域嵌套能力（`SubCanvasContainer` + 递归 `children`）**：
   - 子组件物理锁死在直属父框 `[0..innerW, 0..innerH]` 内自由坐标拖拽/缩放（`clampBoxToBounds` / `clampChildCanvasToBounds` + `TentaclesOverlay` `bounds / snappable`）；
   - 父容器缩放时子块自动内收夹钳与 `整理子块` 一键重排。
4. **多级子块钻取扩展（待手感确认后决定是否一并纳入）**：
   - 将当前单层 `editingContainerId: string | null` 升级为路径栈 `editingPath: string[]`，配合面包屑导航与 `Esc` 逐层退出，支持二级及任意多级子块钻取编辑；
   - 按需评估是否补充容器级 `flex/grid` 槽位重排模式。

---

## ⏳ 待用户具体确认的使用手感清单
- [ ] **双模式与钻取手感**：`🔒 锁定使用 / ✋ 手动布局` 切换、双击/按钮进入子画布及 `Esc` 退出是否顺手
- [ ] **操控手柄细节**：外层旋转手柄是否保留或按需开关；边缘吸附/网格步进是否足够好用
- [ ] **父子联动体验**：调整父面板大小时子块夹钳行为、父内 `anchor` 相互锚定以及「整理子块」是否符合直觉
- [ ] **多级嵌套需求**：是否需要在通用能力中直接开放二级/多级子块路径栈（`editingPath`）钻取，以及是否需要兼容流式槽位重排

---

## 验收与参考源码
- **现有样板源码**：`apps/botanist-studio/src/components/{WorkspaceCanvas.tsx,SubCanvasContainer.tsx,Dock.tsx}`、`apps/botanist-studio/src/workspace/{presets.ts,storage.ts}`
- **底座支撑**：`core/src/schema/app_spec.ts`、`core/src/framework/LayoutResolver.ts`、`libs/tentacles/src/TentaclesOverlay.tsx`
