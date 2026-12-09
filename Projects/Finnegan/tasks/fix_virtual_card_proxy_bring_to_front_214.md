---
id: fix_virtual_card_proxy_bring_to_front_214
title: 修复聚焦态点击后置虚拟代理卡片无法置前的 Bug
status: completed
priority: high
tags:
- bugfix
- frontend
- 3d-stage
session: conversation://2fee6f25-dadd-435b-b0d0-71dc801bcf47
---

# 修复聚焦态点击后置虚拟代理卡片无法置前的 Bug

## 变更概述
修复聚焦态下点击后置 `VirtualCardProxy` 卡片无法置前的问题：在 `.scene` (`transform-style: preserve-3d`) 3D 渲染上下文中，同级元素的前后遮挡由 `translateZ` 而非 CSS `z-index` 决定。原先 `frontend/src/components/cards/VirtualCardProxy.svelte` 在 `isFocusedMode && isOnTop` 时 `translateZ` 为 `125px`（虽然 `z-index` 为 `1005 > 1000` 并点亮了琥珀色边框，但仍小于聚焦 `UICard` 的 `z3d = 160px`），导致无法浮到主卡前面。现将 `isOnTop` 时的 `translateZ` 调整为 `175px`（大于 `160px`），点击主卡仍通过 `onFocusedClick` 重置 `isVirtualCardOnTop = false` 回到 `116px`。

## 验证结论
- **质量与功能验证（PVE 实测）**：
  - `npm run build` (`vite build`): exit 0, `✓ 117 modules transformed`, `dom compile done`。
  - `npm run test` (`node --test src/lib/*.test.ts`): `40/40 suites, 333/333 passed, 0 failed`。
  - `npm run check` (`svelte-check`): `VirtualCardProxy.svelte` 0 errors（仅第 35 行既有 `hasMultiple` unused hint；全仓库存在 42 个既有 `.ts` 导入后缀检查错误，与本次改动无关）。
- **交付与环境流向**：
  - 已通过 Mutagen 同步至 PVE `/root/Projects/Finnegan/frontend/src/components/cards/VirtualCardProxy.svelte`（尚未执行 Git commit/push 与桌面端 `.app` 打包，待公主验收交互效果）。
