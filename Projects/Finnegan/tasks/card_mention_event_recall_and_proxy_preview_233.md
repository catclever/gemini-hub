---
id: card_mention_event_recall_and_proxy_preview_233
title: 全卡片事件内容 @ 引用增强与聚焦态右上角附属卡展示
status: in_review
priority: medium
tags:
- diary
- mention
- frontend
- backend
session: conversation://b5d475e3-3884-4f4f-b140-5476a50a4c25
---

# 全卡片事件内容 @ 引用增强与聚焦态右上角附属卡展示

## 任务目标与背景
全卡片类型通用的“事件内容 @ 引用”增强与聚焦态右上角 `VirtualCardProxy` 附属卡展示方案（来自与公主的架构对齐，已通过 `kb_audit` 审查，不强制依赖日期，不做 3D 舞台悬停连线）。

### 核心需求与技术坐标

1. **无撞名日记默认标题与事件/地点召回**
   - 后端 [`storage.go`](file:///Users/kael/Projects/Finnegan/storage.go)（`ParseCardBundle`）与前端 [`frontend/src/lib/cardTitle.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/cardTitle.ts)（`getCardDisplayTitle`）：为 `diary` 卡片推导默认标题时，跳过纯卡内时段标记行（如 `[中午]`、`[14:30]`、`## 傍晚`），取首段实际事件正文作为标题，避免多篇多时段日记撞名为 `"[中午]"`。
   - 后端 [`app_search_cmd.go`](file:///Users/kael/Projects/Finnegan/app_search_cmd.go)（`SearchLocalCards`）：将日记的 `Location`（地点名称/据点/区域）注入检索索引词，支持通过 `@地点` 或 `@事件关键词` 召回全仓库日记及任意类型卡片。
   - 前端 [`frontend/src/lib/paramCandidateEngine.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/paramCandidateEngine.ts)（`rankSearchCandidates`）：完整保留 `tags`、`location`、`createdAt`、`threads`、`bookTitle` 等字段。
   - 前端 [`frontend/src/components/omnibar/CardCandidateDropdown.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/omnibar/CardCandidateDropdown.svelte)：将写死的 `📄` 升级为按卡片类型区分图标（`📜` 日记 / `💭` 灵感 / `📖` 读书 / `💬` 对话等），展示命中的事件片段与轻量日期角标（辅助辨认，不要求用户输入日期）。

2. **修复 `WritingPaper` 模式 `@` 交互缺陷与精确 `threads` 绑定**
   - 修复 [`frontend/src/components/OmniBar.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/OmniBar.svelte) 在 [`WritingPaper.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/omnibar/WritingPaper.svelte) 模式（`:diary` / `:book` / 长文本）下 `confirmAtInsertion` 读取已卸载的 `omnibarInputEl`（`null`）导致光标插入错位与失焦的问题。
   - 修复 `handleOmnibarKeydown` 中 `:diary` 等模式的 `Escape` 分支抢先拦截导致按 `Esc` 关闭 `@` 候选框时误清空整篇草稿的问题。
   - 卡片提交时优先透传前端 `@` 选中的精确 `{ id, title }`（`trackedThreads`）写入 YAML `threads:`，后端 `ExtractThreadRefs` 继续保留作为纯文本手写（如外部编辑器 Qled）兜底解析。

3. **点击 `@` 胶囊在右上角 `VirtualCardProxy` 展示全仓库附属卡**
   - [`frontend/src/lib/markdownHighlight.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/markdownHighlight.ts)：`MARKDOWN_DOMPURIFY_CONFIG` 放行 `data-thread-id`，`createThemeMentionExtension` 为匹配到 `threads` 的 `.theme-mention` 注入 `data-thread-id` 与可点击态样式。
   - [`frontend/src/components/cards/MarkdownContent.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/MarkdownContent.svelte)：拦截 `.theme-mention` 点击（阻止冒泡到 `UICard`）并向上派发 `mentionClick`（携带目标 `threadId`），经卡片体（含 `DiaryCardBody` / `DiarySegmentTimeline` / `ThoughtCardBody` 等）与 `UICard` 传至 `CosmicStage` / `App`。
   - [`frontend/src/components/CosmicStage.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/CosmicStage.svelte) & [`frontend/src/components/cards/VirtualCardProxy.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/VirtualCardProxy.svelte)：
     - 新增聚焦态受控状态 `activeMentionCardId`（优先于 `echoOf` 在右上角渲染；附带轻巧关闭按钮，切换聚焦卡或退出聚焦时自动清空）。
     - 目标卡片解析覆盖全量已知卡片（舞台 `cards` + `localVaultPool` + 必要时单卡加载回退），不局限于当前 3D 舞台上的卡片。
     - 沿用现有交互：单击置顶、点回主卡退后、双击通过 `App.svelte` 的 `ensureCardStagedInViewport` 将仓库卡召上舞台并切换为主聚焦卡。
     - `VirtualCardProxy` 透传 `allCards` 并兼容 `DiaryCardBody`（`440×468`）在 `320×320` 缩放容器内的展示。

### 验收标准
- Go 与前端单测覆盖：时段日记标题跳过 `[中午]` / `## 14:30`、`SearchLocalCards` 命中地点与正文、`data-thread-id` 渲染与清理安全、`WritingPaper` `@` 光标插入与 `Esc` 行为。
- 端到端交互验证：在 `:diary` 中用 `@事件词` 引用旧日记或任意卡片，聚焦后点击 `@` 胶囊即可在右上角 `VirtualCardProxy` 呼出对应附属卡并支持置顶/双击切换聚焦。

参考 KB：`~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`、`~/.gemini/Projects/Finnegan/kb/knowledge.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证（PVE 远端实测）**：
  - **Go 单测**：
    - `go test -v -count=1 -run "TestParseCardBundle_DiaryDefaultTitleSkipsTimeSegmentHeaders|TestSearchLocalCards_MatchesDiaryLocationWithoutMutatingKeywords|TestMergeExplicitThreads_CaptureDiaryAndDedupe|TestCaptureDiary" .`：**6/6 passed**（注：在并行的 `#235` 草稿文件经 Mutagen 到达前测得）。
    - `go test -v -count=1 ./... -skip TestCurioExternalPlugin_ClosedLoop`：**26/28 testable packages passed**（含 `Finnegan/modules/diary`、`Finnegan/core/search`、`Finnegan/core/keywords`、`Finnegan/core/line`）；`Finnegan` 根包与 `Finnegan/core/webcapture` 因无关并行草稿文件 `*_task_gemini_share_note_distill_backend_235.go` 符号重复而未通过编译。
  - **前端测试与构建**：
    - `cd frontend && npm test`：**107 suites, 0 failures**（终端重绘遮挡了总用例整数，未报错）。
    - `cd frontend && npm run build`（`vite build`）：**Passed**（136 modules transformed，`dist/assets/index.fed41513.js` / `dist/assets/index.00c7e4d0.css`）。
    - `./node_modules/.bin/svelte-check --tsconfig ./tsconfig.json`：**52 pre-existing errors, 1 warning, 119 hints**（与改动前基线完全一致，0 新增错误）。
- **交付与环境流向**：
  - PVE `/root/Projects/Finnegan` 已落地并通过 Mutagen 双向同步至 Mac `/Users/kael/Projects/Finnegan`（未 `git commit`、未打包 `/Applications/Finnegan.app`；并行 `#235` 草稿未触碰）。
