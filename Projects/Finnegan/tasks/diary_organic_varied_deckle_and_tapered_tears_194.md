---
id: diary_organic_varied_deckle_and_tapered_tears_194
title: 重构羊皮卷边缘毛边与非重复渐变细撕裂纹生成逻辑
status: completed
priority: medium
tags:
- diary
- ui
- svg
- parchment
session: c1672485-6e37-4151-b40f-453866902a63
---

# 重构羊皮卷边缘毛边与非重复渐变细撕裂纹生成逻辑

## 变更概述
以确定性随机生成的 160+ 点有机手撕毛边轮廓（每边/角形态互异：浅平磨蚀缺口、单根无分叉渐变尖楔撕裂纹、单一磨蚀残角、无缺口微裂纹）替代原先重复的 5 处 V 形缺口与 Y 形分叉矢量线，配合底纹方向随机镜像，呈现自然且每张不同的古旧羊皮卷风化质感。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - `cd frontend && node --test src/lib/parchmentDeckle.test.ts src/lib/diaryScroll.test.ts src/lib/diaryGeo.test.ts`：4 个套件共 **23/23** PASS（覆盖同 ID 确定性、跨 ID 轮廓与撕裂差异性、`>=150` 高密度外缘与 `[5..95, 5..95]` 正文安全区校验、及无 Y 分叉单闭合渐变细裂纹断言）。
  - `cd frontend && npm run check`：[parchmentDeckle.ts](file:///Users/kael/Projects/Finnegan/frontend/src/lib/parchmentDeckle.ts) 与 [DiaryCardBody.svelte](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/DiaryCardBody.svelte) 均 **0 错误、0 警告**（仅命中测试文件 `parchmentDeckle.test.ts` 既有的 `.ts` 导入后缀提示）。
- **交付状态**：仅修改前端资源逻辑与组件样式（未本地执行 `wails build` / 未推送远端）。
