---
id: yusi_live_input_highlight_246
title: 为输入框增加 ==...== 语丝实时识别高亮样式渲染
status: completed
priority: low
tags:
- yusi
- frontend
- omnibar
- ux
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 为输入框增加 ==...== 语丝实时识别高亮样式渲染

## 变更概述
复用现有 UrlMirroredTextarea 镜像渲染底座，为输入框（紧凑 OmniBar 与展开态 WritingPaper）增加 ==...== 语丝实时识别高亮：
1. frontend/src/lib/markdownHighlight.ts 新增 extractYusiHighlightSpans（跳过代码块、行内反引号、=== / ====、转义 \==、空串及未闭合分隔符，保证精确 UTF-16 偏移）。
2. UrlMirroredTextarea.svelte 新增 highlightYusiLines 与零盒模型偏移的银丝微光底纹样式（.yusi-mirror-highlight）。
3. WritingPaper.svelte 与 OmniBar.svelte 在非 :note / 非 :line / 非命令选择态下开启实时高亮，输入闭合 == 瞬间点亮确认。
4. frontend/src/lib/lineCard.test.ts 补充 extractYusiHighlightSpans 单元测试。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 质量与功能验证：`cd frontend && npm run build && npm test` 退出码 `0`（Vite 生产构建 140 modules / 41 Svelte files 通过；`node --test src/lib/*.test.ts` `402 / 402 passed, 110 suites, 0 failed`，含新增 `extractYusiHighlightSpans` 用例）。
- 交付范围：`markdownHighlight.ts`、`UrlMirroredTextarea.svelte`、`WritingPaper.svelte`、`OmniBar.svelte`、`lineCard.test.ts`。
