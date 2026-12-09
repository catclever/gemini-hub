---
id: diary_location_popover_click_fix_183
title: 修复日记位置与时空穿梭面板内部点击误关闭及重定位按钮文案
status: completed
priority: medium
tags:
- diary
- frontend
- ux
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

## 变更摘要
1. **修复面板内部点击误关闭 (CSS 层叠上下文缺陷)**:
   - `.diary-spatiotemporal-bar` 的 `backdrop-filter: blur(10px)` 形成低层 `z-index` 包含块，导致原本 `.popover-backdrop`（`z-index: 55`）反而盖在面板上方，点击面板输入框会命中透明遮罩触发关闭。
   - 彻底移除 `.popover-backdrop`，改用 `<svelte:window on:mousedown={handleWindowMouseDown} />` + `timeSectionEl.contains(target)` / `locationSectionEl.contains(target)` 判断外部点击；并为 `.diary-spatiotemporal-bar` 设置 `position: relative; z-index: 30;`，保证点击面板内部任意元素都不关闭，点外部立即收起。
2. **重定位按钮文案更直观**:
   - 将面板底部按钮文案从「🔄 自动探测当前城市」改为「📍 重新获取当前定位」。

## 验证结论
- `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 14/14 PASS，0 fail，0 skipped。
- `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte` 零 error 零 warning（输出 `CLEAN`）。
- 遵守 IRON_RULES PVE-Native 规范，未在 Mac 本地执行 `wails build` 或启动 `wails dev`。
