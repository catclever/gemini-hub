---
id: fix_virtual_proxy_height_and_bsky_formatting_217
title: 修复伴随卡高度塌陷、文本截断及 Bsky 正文样式解析
status: in_review
priority: high
tags:
- frontend
- ui
- babel
- atproto
- bugfix
session: f3658556-6644-463d-9bf8-8be0c186e017
---

# 修复伴随卡高度塌陷、文本截断及 Bsky 正文样式解析

## 任务目标与背景
Fix VirtualCardProxy scaled height collapse, deck-controls overlap, BabelCardBody scroll clipping, and add lightweight safe rich-text styling for Bluesky/Babel posts.

1. In `frontend/src/components/cards/VirtualCardProxy.svelte`:
   - Change `.virtual-card-content` from `flex: 1;` to `flex: none;` so `height: 420px; transform: scale(0.7619);` fills the full `320px` card instead of collapsing to ~244px.
   - Add bottom padding clearance when `isStackDeck` is true (`padding-bottom: 78px` in 420px space) so the footer sits cleanly above `.deck-controls` (`< 2/2 >`).
2. In `frontend/src/lib/babelFormat.ts` (plus unit tests in `frontend/src/lib/babelFormat.test.ts`):
   - Implement `unwrapTranslationJson(raw: string): string` for defensive unwrapping of legacy `{"translation": "..."}` / truncated JSON strings (also wire into `stageDecay.ts` `toCosmicCard`).
   - Implement `formatBabelTextHtml(text: string): string` using `Marked` + `DOMPurify` (inline links, `@handle` mentions, `#hashtag` pills, preserved line breaks/paragraphs, safe escaping).
3. In `frontend/src/components/cards/BabelCardBody.svelte`:
   - Render formatted HTML safely via `formatBabelTextHtml` + `unwrapTranslationJson`, intercepting link clicks in focused mode via `BrowserOpenURL` (and disabling link pointer-events when unfocused).
   - Remove duplicate nested `overflow-y: auto` from `.babel-card-body.focused .twinkle-container` and `.single-container` so `.babel-content` is the sole clean scroll container without harsh mid-glyph clipping.
4. Verify in `frontend/` on PVE with `npm test`, `npm run check`, and `npm run build`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**: PVE 运行 `npm test` 全部通过（`343/343` tests, `95` suites, `0` fail）；`npm run build` (`vite build`) 编译通过（118 modules，产出 `dist/assets/index.8ef96439.js`）；`svelte-check` 在本次新增/修改文件（`VirtualCardProxy.svelte`, `BabelCardBody.svelte`, `babelFormat.ts`）及 `stageDecay.ts` 新增调用处无新增错误/警告（全量 42 条错误均为历史遗留 `.ts` 后缀导入与既有类型问题）。
- **交付追踪**: 改动已落盘 PVE `/root/Projects/Finnegan` 并通过 Mutagen 同步至 Mac 本地工作区（待公主界面实测确认后收口）。
