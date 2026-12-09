---
id: fix_virtual_card_proxy_perspective_clipping_215
title: 修复虚拟代理卡片 3D 透视外扩导致上方与右侧裁切的 Bug
status: completed
priority: high
tags:
- bugfix
- frontend
- 3d-stage
session: conversation://2fee6f25-dadd-435b-b0d0-71dc801bcf47
---

# 修复虚拟代理卡片 3D 透视外扩导致上方与右侧裁切的 Bug

## 变更概述
1. **逆透视位置补偿 ([VirtualCardProxy.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/VirtualCardProxy.svelte))**：`.cards-wrapper` 使用 `perspective: 1000px`，原先 `top: 40px; right: 40px` 在 `translateZ`（116px / 125px / 175px）下会沿屏幕中心向外放大 13%~21%，把卡片顶部和右侧直接推出视口外导致裁切。现通过逆透视公式动态计算 `proxyTopStyle` 与 `proxyRightStyle`（固定视觉上边距 `60px`、右边距 `56px`），并将置前 `translateZ` 定为 `170px`（仍在主卡 `160px` 前方），切换置前/置后时不再漂移或越界。
2. **聚焦态边角遮罩穿透 ([CosmicStage.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/CosmicStage.svelte))**：为 `.cards-wrapper.elevated` 补上 `-webkit-mask-image: none; mask-image: none;`，消除径向渐变遮罩对右上角卡片边角的半透截断。

## 验证结论
- **质量与功能验证（PVE 实测）**：
  - `npm run build` (`vite build`): exit 0, `✓ 117 modules transformed`, `dom compile done`。
  - `npm run test` (`node --test src/lib/*.test.ts`): `40/40 suites, 333/333 passed, 0 failed`。
- **交付与环境流向**：
  - 已通过 Mutagen 同步至 PVE `/root/Projects/Finnegan/frontend/src/components/cards/VirtualCardProxy.svelte` 与 `/root/Projects/Finnegan/frontend/src/components/CosmicStage.svelte`。
