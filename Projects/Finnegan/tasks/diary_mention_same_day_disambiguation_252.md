---
id: diary_mention_same_day_disambiguation_252
title: 同日多篇日记 @ 引用按需自动消歧（日期·标题/时刻）与顺序配对
status: completed
priority: medium
tags:
- diary
- mention
- frontend
- backend
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 同日多篇日记 @ 引用按需自动消歧（日期·标题/时刻）与顺序配对

## 任务目标与背景
实现方案 A：同一天有多篇日记时的 `@` 引用按需自动消歧与同名 `threads` 按出现顺序配对：
1. `frontend/src/lib/cardTitle.ts`：`getCardMentionLabel(c, contextCards?)` 在同日无其他日记时保持清爽的 `YYYY-MM-DD`；当同日存在 ≥ 2 篇日记时自动消歧为 `YYYY-MM-DD·标题`（仅限显式自定义标题，排除从首行正文自动推导的标题）或 `YYYY-MM-DD·HH:MM`；
2. `frontend/src/components/OmniBar.svelte`：`selectAtCard` 传入全量候选池 `[...cards, ...localVaultPool, ...atCandidateItems]` 做同日碰撞检测；
3. `frontend/src/lib/markdownHighlight.ts`：`createThemeMentionExtension` 对同名 `activeThreads` 按出现顺序依次配对 `data-thread-id`（超额重复提及钳制到最后一项）；
4. `app_capture.go`：`ExtractThreadRefs` 兼容解析 `YYYY-MM-DD·HH:MM` 与 `YYYY-MM-DD·标题`。

补齐 Go 与前端单元测试并在 PVE 实测验证。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - `go test -v -count=1 -run "TestMergeExplicitThreads_CaptureDiaryAndDedupe|TestCaptureDiary" .`：**7 / 7 passed**（1.844s）。
  - `cd /root/Projects/Finnegan/frontend && npm test`：**418 / 418 passed, 0 failed**（114 suites，含新增 `cardTitle.test.ts` 同日碰撞测试与 `markdownHighlight.test.ts` 顺序配对测试）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`（`vite build`）：构建成功（145 modules transformed，`dist/assets/index.ff9899e2.js` / `dist/assets/index.cc5ad262.css`，耗时 1.95s）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 与 Mac `/Users/kael/Projects/Finnegan` 已双向同步（尚未重新打包 `/Applications/Finnegan.app`）。

- **macOS 本地打包与安装**：已随 `#254` 执行 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）一并签名安装至 `/Applications/Finnegan.app`。
