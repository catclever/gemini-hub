---
id: diary_upward_lifted_ends_and_flared_corners_200
title: 反转羊皮卷三维卷曲朝向为中部贴平与上下四角向镜头正面翘起
status: completed
priority: medium
tags:
- diary
- ui
- parchment
- 3d
session: c1672485-6e37-4151-b40f-453866902a63
---

# 反转羊皮卷三维卷曲朝向为中部贴平与上下四角向镜头正面翘起

## 变更概述
将羊皮卷手记卡片的三维卷曲朝向彻底反转为「中部贴平、上下两端与四角向正面镜头明显翘起」：修改 parchmentDeckle.ts 为中部微收腰 + 四角透视外展，并在 DiaryCardBody.svelte 中引入贴合中部的 .sheet-stage-wrap、四组斜向外展的 .curl-shadow 翘角悬空投影及迎光高光卷边（保留四角暖褐包浆）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts`：4 个套件共 **25/25** PASS（含 [parchmentDeckle.test.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.test.ts) 新增校验：左右侧边在中部 `y≈50%` 比上下翘角深 `>=0.8%`、上下边中心比翘起四角深 `>=0.6%` 且 `[5..95, 5..95]` 正文中心完全受保护）。
  - `cd frontend && npm run check`：[parchmentDeckle.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.ts) 与 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 均 **0 错误、0 警告**（仅命中测试文件既有的 `.ts` 导入后缀提示）。
- **交付状态**：仅更新前端几何模块、样式、模板与单元测试（未本地执行 `wails build` / 未推送远端）。
