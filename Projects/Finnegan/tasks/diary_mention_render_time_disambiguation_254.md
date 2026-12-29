---
id: diary_mention_render_time_disambiguation_254
title: 日记 @ 引用纯渲染态动态消歧（后续补写同日日记零改盘）
status: completed
completed_at: 2026-12-29T09:19:04.289Z
priority: medium
tags:
- diary
- mention
- frontend
- ux
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 日记 @ 引用纯渲染态动态消歧（后续补写同日日记零改盘）

## 任务目标与背景
实现纯渲染态动态消歧（零改写历史 `.diary.md` 文件）：当旧卡片引用了某篇无歧义的 `@2026-10-09` 日记、而后来用户又在同一天补写了另一篇日记时，在渲染胶囊时根据 `threadId` 和当前全量卡片池实时消歧为 `@2026-10-09·07:35`（或显式 `@2026-10-09·标题`）并附带 hover 事件摘要 `title` tooltip；若后续删掉同日另一篇则自动恢复为 `@2026-10-09`。

涉及文件：
- `frontend/src/lib/markdownHighlight.ts`：`MARKDOWN_DOMPURIFY_CONFIG.ADD_ATTR` 放行 `title`，新增可选 `resolveMentionLabel(threadId, rawText)` 钩子（默认行为完全向后兼容）；
- `frontend/src/components/cards/MarkdownContent.svelte`：新增可选 `allCards` 属性，按 `threadId` 反查目标 `diary` 并调用 `getCardMentionLabel(target, allCards)` 与 `getCardDisplayTitle(target)` 动态渲染消歧文本与 tooltip；
- `frontend/src/components/cards/DiaryCardBody.svelte` 与 `DiarySegmentTimeline.svelte`：透传 `allCards={mergedDiaryPool}`；
- `frontend/src/lib/markdownHighlight.test.ts`：补充动态消歧、tooltip、HTML 转义单测。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `cd /root/Projects/Finnegan/frontend && npm test`：**419 / 419 passed, 0 failed**（114 suites，含新增 `markdownHighlight.test.ts` 动态消歧与 HTML 转义 tooltip 单测）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（145 modules transformed，`dist/assets/index.95bf5eca.js` / `dist/assets/index.cc5ad262.css`，耗时 2.03s）。
- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`（一并包含 `#252`）。
