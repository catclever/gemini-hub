---
id: adaptive_viewport_fit_and_proportional_child_scaling_015
title: 实现通用画布视口 Fit 缩放与父子比例联动缩放能力并接入 Botanist Studio
status: in_review
priority: high
tags:
- core
- tentacles
- botanist-studio
- layout-engine
session: conversation://c468a85d-fdba-4b6b-bb4c-bc78726e5a57
---

# 实现通用画布视口 Fit 缩放与父子比例联动缩放能力并接入 Botanist Studio

## 任务目标与背景
在 @agent-k/core、@agent-k/tentacles 实现两项通用自适应布局能力，并接入 apps/botanist-studio：
1. 画布视口 Fit 缩放算法（computeLayoutBoundingBox / computeViewportFit）+ Artboard 可控平移与居中适配，实现首次加载与切换预设自动 Fit 缩放及右下角一键「适配窗口」，绝对不改写组件原始像素坐标。
2. 父子容器比例联动缩放算法（scaleComponentsToBounds），严格遵循相对中心点物理引擎（resolveAbsoluteLayout + inverseKinematics），保留兄弟锚点关系与最小尺寸保底，并递归支持嵌套 children；在 botanist-studio 父容器尺寸变更时替代纯 clamp 接入。

## 验收标准
- `@agent-k/core` 单元测试（Vitest）覆盖 computeLayoutBoundingBox / computeViewportFit / scaleComponentsToBounds（含锚点、最小尺寸、多级递归、边界零值）。
- `@agent-k/core`、`@agent-k/tentacles`、`@agent-k/botanist-studio` 均通过 `tsc --noEmit` 与 `npm run build`，无 `src/` 目录下 `.js/.jsx` 污染。
- PVE 预览服 `http://172.16.51.19:5178/` 热更新验证无报错。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量验证**：
   - 单元测试（复用开发子代理沙盒实测结果）：`./node_modules/.bin/vitest run --root core tests/LayoutResolver.test.ts` -> **37/37 passed**（新增 13 条用例覆盖 `computeLayoutBoundingBox`、`computeViewportFit`、`scaleComponentsToBounds`，含锚点链、最小尺寸、3 级递归 chrome 扣除与零值容错）。
   - 全仓类型检查：`tsc --noEmit` 覆盖 `core`、`libs/tentacles`、`apps/botanist-studio`、`shoggoth` 均通过（0 错误，无 `src/` 下 `.js/.jsx` 污染）。
   - PVE 生产构建（`/root/Projects/agent_k`）：
     - `@agent-k/core`: `npm run build` -> `638 modules transformed`, `3.82s`
     - `@agent-k/tentacles`: `npm run build` -> `1475 modules transformed`, `5.37s`
     - `@agent-k/botanist-studio`: `npm run build` -> `3592 modules transformed`, `4.45s`
   - PVE 预览服热更新：`http://127.0.0.1:5178/` 返回 `HTTP 200`，`WorkspaceCanvas.tsx` 已实时加载 `computeViewportFit` 与「适配窗口」。
2. **交付追踪**：
   - 本地与 Mutagen 实时同步至 PVE `/root/Projects/agent_k`（待公主实测手感确认后再决定是否提交 git）。
