---
id: diary_parchment_scroll_visual_and_full_text_fix_187
title: Fix diary focused full-text truncation and craft textured 3D parchment scroll
  art
status: completed
priority: high
tags:
- diary
- ui
- visuals
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

## 改动摘要
1. **修复聚焦态日记正文 5 行截断并重塑手记阅读排版**：
   - `frontend/src/components/cards/DiaryCardBody.svelte`：聚焦态调用 `<MarkdownContent content={entry.content || ''} threads={entry.threads} isFocused={true} />`（此前遗漏 `isFocused={true}` 导致回落到 `:not(.focused)` 规则被 `-webkit-line-clamp: 5` 截断）；散落态传入 `isFocused={false}` 与 `threads={card.threads}`（移除无效的 `compact={true}` 属性）；使用静态导入 `OpenCardInEditor` 与安全的 `alt` 文本消除了全部 TypeScript 与 A11y 诊断。
   - 聚焦态正文改用宋体/衬线暖焦糖墨水排版，支持展示每条手记 `#标签`，取消生硬矩形悬停框改为细腻左侧边线反馈。
2. **生成古羊皮纸纹理素材并打造 3D 物理卷轴器型**：
   - 通过 `image-generator` 生成全幅 1:1 手工古羊皮纸/仿羊皮纸肌理素材（暖象牙米白明亮书写区、边缘微焦琥珀做旧与右下角极淡星盘水印），经 `sips` 优化输出为 `frontend/src/assets/images/diary-parchment.jpg`（1024x1024，178KB）。
   - `frontend/src/UICard.svelte`：移除 `.card.diary-parchment` 外部白色方框投影与生硬的 8px 棕条顶底边框，令外壳透明且 `overflow: visible`，使 VIP/Aura 遮罩精准贴合展开纸面内部而不露出直角边框。
   - `frontend/src/components/cards/DiaryCardBody.svelte`：重构上下 3D 卷轴滚筒（纹理卷纸筒 + 接缝阴影 + 车床胡桃木与做旧黄铜轴端）与展开的羊皮纸正文纸面，散落态（204x194）与聚焦态（440x468）共享统一器型与质感。
   - `frontend/src/components/cards/DiaryDatePicker.svelte`：用精致浮雕朱红火漆印章 SVG 取代 `📜` emoji，复古月历浮层同步融入羊皮纸纹理与 `on:wheel|stopPropagation` 滚动隔离。
   - `frontend/src/lib/diaryScroll.ts`：`DiaryCard` 接口补充 `threads` 可选字段。

## 验证结论
- `cd frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts src/lib/stageDecay.test.ts`: 23/23 PASS（3 个测试套件全过）。
- `cd frontend && npm run check`: 修改文件 `DiaryCardBody.svelte`、`DiaryDatePicker.svelte`、`UICard.svelte`、`diaryScroll.ts` 均 0 errors、0 warnings（`DiaryCardBody.svelte` 原有的 2 处错误与 1 处 A11y 警告已全部清零；全项目剩余 34 个错误与 1 个警告均位于未改动的既有文件）。
- `frontend/src/assets/images/diary-parchment.jpg`: 经 `sips` 与视觉 inspect 核验为 1024x1024 JPEG（178KB），无外露木棍/文字噪点，中心亮洁可读。
