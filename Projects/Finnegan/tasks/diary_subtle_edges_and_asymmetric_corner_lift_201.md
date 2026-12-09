---
id: diary_subtle_edges_and_asymmetric_corner_lift_201
title: 收敛羊皮卷上下边中部凹陷并重构四角不对称翘起光影
status: completed
priority: medium
tags:
- diary
- ui
- parchment
session: c1672485-6e37-4151-b40f-453866902a63
---

# 收敛羊皮卷上下边中部凹陷并重构四角不对称翘起光影

## 变更概述
优化羊皮卷上下边界弧度与四角不对称翘起自然度：大幅收敛上下边中部内凹至极轻柔微弧（~0.34% 并错位偏移），减弱左右收腰；在 parchmentDeckle.ts 引入每张卡片独有的不对称四角翘起权重（cornerLift）与微偏受光角，联动至 DiaryCardBody.svelte 四组 .curl-shadow 倾角/透明度与倾斜高光卷边（上 24px/58px、下 30px/70px），摆脱机械对称感。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts`：4 个套件共 **25/25** PASS（含 [parchmentDeckle.test.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.test.ts) 新增的上下平缓弧度 `<= 0.9%`、四角独立不对称权重 `cornerLift` 与上下倾斜受光角检验）。
  - `cd frontend && npm run check`：[parchmentDeckle.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.ts) 与 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 均 **0 错误、0 警告**（仅命中测试文件既有的 `.ts` 导入后缀提示）。
- **交付状态**：已更新 [parchmentDeckle.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.ts) 与 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte#L117)（未本地执行 `wails build` / 未推送远端）。
