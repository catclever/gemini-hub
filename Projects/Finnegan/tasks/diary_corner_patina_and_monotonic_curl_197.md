---
id: diary_corner_patina_and_monotonic_curl_197
title: 消除上下卷边波浪条纹错觉并将做旧色泽集中至羊皮纸四角边缘
status: completed
priority: medium
tags:
- diary
- ui
- parchment
session: c1672485-6e37-4151-b40f-453866902a63
---

# 消除上下卷边波浪条纹错觉并将做旧色泽集中至羊皮纸四角边缘

## 变更概述
去除 DiaryCardBody.svelte 中 .curl-lip 明暗交替条纹以消除残留波浪错觉，改为由纸张上下卷边向纸面中心单调平滑晕开的柔和卷曲过渡，并将做旧暖褐包浆自然集中到四角与外缘，保持中部素净浅象牙白。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `cd frontend && npm run check`：针对 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 输出 `ZERO diagnostics`（0 错误、0 警告）。
  - `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts`：**11/11** 用例全部通过。
- **交付状态**：已更新 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte#L376-L458) 中 `.scroll-sheet::after` 四角做旧包浆与 `.curl-lip.top / .bottom` 单调柔和卷曲渐变（未本地执行 `wails build` / 未推送远端）。
