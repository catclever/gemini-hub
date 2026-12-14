---
id: yusi_frontend_line_card_and_backtrack_229
title: 实现「语丝」(line) 前端诗签双态渲染、母卡轻高亮与溯源回看
status: in_review
priority: medium
tags:
- yusi
- phase1
- frontend
- virtual-card
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 实现「语丝」(line) 前端诗签双态渲染、母卡轻高亮与溯源回看

## 任务目标与背景
实现「语丝」(type: line) 一期前端渲染与交互闭环（设计文档：design/2026-12-14_yusi_virtual_line_card_design.md）：
1. MarkdownContent.svelte（及日记等卡片正文）支持 ==...== 行内标记渲染为克制的银丝底纹/淡珀微光。
2. 新增 LineCardBody.svelte 并注册至 cardRegistry.ts 与 cardType.ts（同步支持 `:line ` 独立录入）：
   - 200×190 散落态：留白诗签衬线排版，仅展示该句与极淡出处日期角标，不透出母日记正文。
   - 420×420 聚焦态：干净诗签正文、独立标签、一键复制纯句按钮、底部安静「回溯原境」入口（点击召唤母卡）。
3. CosmicRayNetwork.svelte 悬停虚拟语丝时，若母卡同在舞台则拉出极细银色溯源连线。
4. 舞台与活水混排控制（ambientStage / stageDecay）：为虚拟语丝设定单屏温和偶遇配额上限（如 1~2 张），避免短句淹没日常宇宙舞台。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 质量与功能验证 (PVE dev 子代理实测)
- 实施：新增 `frontend/src/components/cards/LineCardBody.svelte`（200×190 散落态脱敏诗签 + 420×420 聚焦态「复制语丝」与「回溯原境」母卡召唤）、`frontend/src/lib/lineCard.ts`（`line:bundle_synced` 池同步、单屏虚拟语丝偶遇配额控制、出处格式化）；扩展 `MarkdownContent.svelte` 支持 `==...==` 银丝微光渲染、`cardRegistry.ts` / `cardType.ts` / `OmniBar.svelte` / `App.svelte` 注册 `:line` 类型与 `CaptureLine` 录入、`CosmicRayNetwork.svelte` / `cosmicRayEngine.ts` 悬停银色溯源连线，以及 `core/ambient/engine.go` / `stageDecay.ts` / `ambientStage.ts` 温和偶遇上限。
- 验证：
  - 前端单测：`cd frontend && npm test` (`node --test src/lib/*.test.ts`) `378 / 378 tests passed, 106 suites, 0 failed, 0 skipped`
  - 前端构建：`cd frontend && npm run build` (`vite build`) `PASS — 136 modules transformed, 39 Svelte files compiled cleanly`
  - Go 单测：`go test -v ./core/ambient/...` `8 / 8 passed`；`go test -skip TestCurioExternalPlugin_ClosedLoop .` `PASS (0.919s)`（注：离线沙箱下未联网跑 `TestCurioExternalPlugin_ClosedLoop`）。
