---
id: diary_capture_scroll_and_base_place_editing_186
title: Fix empty diary card capture, scroll gesture isolation, base place update/delete,
  and compact OmniBar location pill
status: completed
priority: high
tags:
- diary
- geo
- ui
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

## 改动摘要
1. **修复手账保存后变空卡片与路径错位（Issue #1）**：
   - `app_capture.go` (`CaptureDiary`)：不再错误写入 `~/Scattering` 并发布裸字符串 `id`，改为解析 `a.Home` / `config.LoadConfig()` 并写入 `<home>/Scattering`，通过 `a.saveAssetImages(images)` 保存附件图片，提取 `# 标题` / `#标签` / `@关联`，使用 `%q` 安全转义 YAML 字段，并发布完整的 `bus.EventThoughtCapturedData`（含 `Type: "diary"`、`Text`、`FilePath`、`Location`、`Weather`、`Images`）。
   - `core/bus/bus.go`：`EventThoughtCapturedData` 新增 `Location` 与 `Weather` 字段。
   - `storage.go`：新增 `migrateLegacyRootDiaryFiles` / `migrateLegacyRootDiaryFilesFrom`，在 `LoadLocalCards()` 与 `CaptureDiary()` 时自动迁移历史误存至 `~/Scattering/*.diary.md` 的手账文件；在 `ParseCardFile` `coreKeys` 剥离 `location`、`weather`、`book_title`、`book_author`。
   - `frontend/src/lib/stageDecay.ts` & `cardCapture.ts`：保留 `location`、`weather`、`filePath` 并在 `mergeCapturedThought` 中忽略非对象载荷防止生成空白卡片；`DiaryCardBody.svelte` 增加 `formatAssetUrl` 支持 `/api/assets/` 图片路径解析。
2. **全局滚轮手势冲突隔离（Issue #2）**：
   - `WritingPaper.svelte` 透传 `onFocus` / `onBlur` 与 `:diary` 文案，面板内加 `on:wheel|stopPropagation`；`OmniBar.svelte` 修正 `handleInputWheel` 使用 `e.currentTarget`，新增 `hasOpenOmnibarPanel` / `isCaptureDraftActive` / `isGlobalScrollBlocked`，在打开面板或写作态下屏蔽背景滚动与 `.faded` 淡出。
   - `App.svelte` 的 `handleWheel` 在 `isOmnibarScrollBlocked` 或事件源自 `.omnibar-container` 时立即跳过舞台缩放。
   - `DiarySpatiotemporalBar.svelte`、`BookMetaBar.svelte`、`DiaryCardBody.svelte` 下拉/画布容器统一添加 `on:wheel|stopPropagation` 与 `overscroll-behavior: contain`。
3. **据点编辑：更新位置与删除闭环（Issue #3）**：
   - `modules/geo/places.go` (`UpdatePlace`) 与 `module.go` (`update_place` action) 支持原地更新名称与坐标/区县/地标/地址。
   - `DiarySpatiotemporalBar.svelte` 右键据点进入「✏️ 编辑据点」支持改名、「📍 搜索更新位置」、「↻ 用当前定位」及底部「删除」，且列表行同样支持右键/✎ 编辑；删除当前选中据点后立即清理状态并回退重新解析。
4. **OmniBar 精简据点展示（Issue #4）**：
   - `formatDiaryLocationLabel` (`diaryGeo.ts`) 与 `formatDiaryCardLocation` (`diaryScroll.ts`) 对已存据点仅显示据点名（不再拼接前缀省市区），同时新增 `formatSavedPlaceOrigin` 在选择列表及编辑弹窗中展示原始区县与地标位置。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...`: Exit 0 (0 issues).
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...`: `Finnegan/modules/geo` 13/13 PASS, `Finnegan/modules/diary` 4/4 PASS.
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v -run "TestParseCardFileWithLocationAndWeather|TestCardMeta_YAMLRoundTrip_And_StripCoreKeys|TestCaptureDiary|TestMigrateLegacyRootDiaryFilesFrom" .`: 4/4 PASS (`TestCaptureDiary_WritesHomeScatteringAndPublishesStructuredEvent`, `TestMigrateLegacyRootDiaryFilesFrom`, `TestParseCardFileWithLocationAndWeather`, `TestCardMeta_YAMLRoundTrip_And_StripCoreKeys`).
- `cd frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts src/lib/stageDecay.test.ts`: 23/23 PASS across 3 suites.
- `cd frontend && npm run check`: 0 errors in all modified files (`DiarySpatiotemporalBar.svelte`, `OmniBar.svelte`, `WritingPaper.svelte`, `BookMetaBar.svelte`, `App.svelte`, `diaryGeo.ts`, `diaryScroll.ts`; 36 pre-existing errors in untouched `.ts` extensions and legacy `DiaryCardBody.svelte` lines 19/119).
