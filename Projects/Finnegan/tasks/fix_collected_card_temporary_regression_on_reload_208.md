---
id: fix_collected_card_temporary_regression_on_reload_208
title: 修复已收集落盘卡片重启与热更新后误判回未收集临时卡的问题
status: completed
priority: high
tags:
- bugfix
- frontend
- lifecycle
session: conversation://d594a928-dd5c-4138-af8b-7ba9463e18c1
---

# 修复已收集落盘卡片重启与热更新后误判回未收集临时卡的问题

## 任务目标与背景
统一 isTemporaryCard 对已落盘卡片（filePath 非空）的持久化判定，在 toCosmicCard、cardCapture、auraSearch 及 App.svelte 冷启动/代谢驱逐路径显式维护 isTemporary: false；同时在 stageCandidate 与 replenishStageCandidates 中修复倒序加载时子卡先于母卡上台导致的层叠坐标未对齐与首屏卡位不足问题。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **Quality Verification**:
  - `cd frontend && node --test src/lib/*.test.ts`: **319/319 pass, 0 fail** (90 suites, exit 0), including新增 `Collected disk cards preserve permanent state across cold start, promotion, update, search, and child-before-mother staging` 用例（覆盖 `bugu` / `atproto` / `agora` / URL `chat_log` 落盘恢复、RAM 临时卡区分、倒序子先于母加载时的层叠坐标对齐与卡位补足、`promoteCardInPools` / `updateCardInPools` / `transformSearchResults` 持久化标记保留）。
  - `cd frontend && ./node_modules/.bin/svelte-check --tsconfig ./tsconfig.json --output machine`: `App.svelte`、`UICard.svelte`、`CardCollectControl.svelte`、`stageCoords.ts`、`stageDecay.test.ts` **0 新增错误/警告**（全量 675 文件中仅存既有 `.ts` 后缀导入约束提示与 `stageDecay.ts` 原有第 191 行类型提示）。
- **Delivery Trace**:
  - 已修改本地工作区 `frontend/src/lib/stageCoords.ts`、`frontend/src/lib/gravityFallback.ts`、`frontend/src/UICard.svelte`、`frontend/src/components/cards/CardCollectControl.svelte`、`frontend/src/lib/stageDecay.ts`、`frontend/src/lib/cardCapture.ts`、`frontend/src/lib/auraSearch.ts`、`frontend/src/App.svelte` 及 `frontend/src/lib/stageDecay.test.ts`（通过 Mutagen 自动同步至 PVE，按项目规范未在 Mac 本地执行编译打包）。
