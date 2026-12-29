---
id: yusi_search_meta_and_click_highlight_open_251
title: 修复搜索丢失语丝 meta 与滚动偏移，并支持聚焦态点击高亮直达语丝卡
status: completed
priority: high
tags:
- yusi
- bugfix
- search
- ux
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 修复搜索丢失语丝 meta 与滚动偏移，并支持聚焦态点击高亮直达语丝卡

## 变更概述
修复搜索结果丢失语丝 meta 与视口偏移问题，并支持在聚焦态卡片正文直接点击 ==高亮语丝== 打开对应语丝卡：
1. frontend/src/lib/auraSearch.ts：transformSearchResults 未命中 knownMap 时补齐透传 meta/createdAt/keywords/tags/threads/location/weather 等字段；calculateSearchRepulsion 新增 viewportY 参数，确保在任意滚动深度搜索都能落在当前视口附近。
2. frontend/src/components/cards/MarkdownContent.svelte：聚焦态 mark.yusi-highlight 增加可点击光影反馈与点击分发 finnegan:open-yusi 自定义事件。
3. frontend/src/App.svelte：传入 viewportY = Math.round($scrollExpansion * 300)，并监听 finnegan:open-yusi 优先匹配当前母卡下的虚拟语丝卡、召唤到当前视口并聚焦。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 实际文件核查：已确认 `/Users/kael/Documents/Finnegan/Scattering/20261212-2200-01MB0DXTM835Y5TS5NSVPZ4R36.diary.md` 后端已正常提取并写入 2 条语丝 `excerpts:`（`01MB0DYMRRHCP1515066SBHHWJ` 与 `01MB0FFWMA8H5ACEBJWC4AX6QK`）。
- 质量与功能验证：`cd frontend && npm run build && npm test` 退出码 `0`（Vite 生产构建 145 modules / 42 Svelte files 通过；`node --test src/lib/*.test.ts` `423 / 423 passed, 115 suites, 0 failed`）。
- 交付范围：`auraSearch.ts`、`App.svelte`、`MarkdownContent.svelte`。
