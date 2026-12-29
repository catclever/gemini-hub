---
id: tag_place_dual_entry_ui_and_constellation_260
title: 实现标签↔地点双入口轻量弹窗 UI、📍角标提示与星图连带召回
status: in_review
priority: high
tags:
- geo
- frontend
- ui
- constellation
session: conversation://e4ee84da-7526-4a56-96c7-328c4fe3bcba
---

## 目标
实现普通卡片 `#标签 ↔ 地点（Place）` 的轻量双入口 UI 与星图连带召回（不动 `DiaryCardBody`、`DiarySpatiotemporalBar`、`::元素`）：
1. **双入口**：（a）卡片标签右键或点击已绑定标签旁的 `📍` 小图标；（b）OmniBar `/place` 命令（含 `/place he-cafe`）。
2. **三层联动**：悬停/查看显示地点轻角标与地址；点标签开星图连带召回 `location.placeId` 指向绑定地点的日记/卡片；搜索联动由并行后端任务提供。

## 具体要求
1. **`frontend/src/lib/tagPlaceStore.ts` + `tagPlaceStore.test.ts`**：
   - 导出 `SavedPlace`、`TagPlaceBinding`、`normalizePlaceTag`（与 Go `geo.NormalizePlaceTag` 1:1 对齐：去 `#`/`*`、空白折叠为 `-`、小写）、`buildTagPlaceMap`、`getPlaceForTag`、`formatPlaceSummary`（如 `静安 · He Cafe` 或 `He Cafe · 地址`）。
   - 导出 Svelte `writable` store：`tagPlaceMap`（`Map<string, SavedPlace>`）与 `savedPlaces`（`SavedPlace[]`）。
   - 封装 RPC（`ExecuteModuleAction('geo', ...)`）：`refreshTagPlaces()`、`bindTagToPlace(tag, placeId)`、`unbindTagFromPlace(tag, placeId?)`、`createAndBindPlace(tag, candidate)`（操作完成后自动 `refreshTagPlaces()`）。
   - 编写单测 `frontend/src/lib/tagPlaceStore.test.ts`（`node:test` + `.ts` 显式扩展名）。
2. **`frontend/src/lib/tagNetwork.ts` + `tagPlaceConstellation.test.ts`**：
   - `TagConstellationParams` 新增可选 `tagPlaceMap?: Map<string, { id: string }>`。
   - 新增 `cardMatchesTagOrPlace(card, tag, tagPlaceMap)`：命中 `cardHasTag || cardHasKeyword`，**或**绑定地点存在且 `card.location?.placeId === boundPlace.id`。
   - 在 `activateTagConstellation`（舞台抬升 + 光环 trace）与 `findUnstagedMatchingCards` 中使用它。
   - 新增单测验证点击 `#he-cafe` 时能连带召回 `location.placeId === 'place_he_cafe'` 的日记卡，且不传 `tagPlaceMap` 时保持原有行为。
3. **`frontend/src/components/TagPlacePopover.svelte`**：
   - 轻盈精致的浮层弹窗，支持两种模式：
     - **指定标签模式**（标签右键 / 点 `📍` 触发，定位在触发点附近并自动 viewport clamp）：展示当前绑定地点详情（名称、区县/地标/地址、坐标、`解绑`、`更换地点`），列出已有 `savedPlaces` 一键绑定，并提供在线搜店输入框（调用 `diaryGeo.ts` 的 `searchGeoPlaces`）一键创建并绑定。
     - **命令管理模式**（`/place` 触发，顶部居中）：支持输入/搜索已有标签（从 `allKnownTags` 筛选或新建自定义标签名），下方展示当前全部已绑定 `tag → place` 列表（点击可编辑/解绑），选中标签后进入同一套绑定/搜店流程。
   - Escape 或点击遮罩关闭。
4. **卡片标签角标与双入口透传**：
   - 在 5 个非日记卡片正文（`ThoughtCardBody.svelte`、`NoteCardBody.svelte`、`BookCardBody.svelte`、`ChatLogCardBody.svelte`、`BabelCardBody.svelte`）：
     - 订阅 `$tagPlaceMap`，若标签已绑定地点则在标签内/旁渲染极轻的 `📍` 小角标（带 `title={formatPlaceSummary(place)}` Tooltip），点击 `📍` 或右键标签（`on:contextmenu|preventDefault|stopPropagation`）派发 `tagPlace` `{ tag, x: e.clientX, y: e.clientY }`。
   - 在 `UICard.svelte` 与 `CosmicStage.svelte` 透传 `on:tagPlace`。
   - 在 `App.svelte`：
     - `onMount` 调用 `refreshTagPlaces()`；
     - `handleTagClick` 向 `toggleTagConstellation` 传 `tagPlaceMap: $tagPlaceMap`（并同步扩展 `toggleTagConstellation` 透传参数）；
     - 监听 `on:tagPlace` 打开 `TagPlacePopover`（anchor 模式）；
     - 在命令执行中识别 `cmd.id === 'geo:place'` / `res?.openPlaceManager` 打开 `TagPlacePopover`（command 模式，预填 `res?.query || textQuery`）；
     - 挂载 `<TagPlacePopover />`。
   - 不改动 `DiaryCardBody.svelte`、`DiarySpatiotemporalBar.svelte`、`diaryElements.ts`、`markdownHighlight.ts`。

## 验证命令
`cd frontend && npm test && npm run build`

## 验证结论
- **质量验证（PVE 单测与构建，直接复用 PVE dev 单次执行证据）**:
  - `cd /root/Projects/Finnegan/frontend && npm test` — **PASS**（**432 passed, 0 failed, 0 skipped**，120 suites，含新增 `tagPlaceStore.test.ts` 与 `tagPlaceConstellation.test.ts`）
  - `cd /root/Projects/Finnegan/frontend && npm run build` — **PASS**（`vite build`，148 modules transformed，产物写入 `frontend/dist/`）
  - 信号文件 `/tmp/tag_place_ui_251.signal` = `DONE`
- **交付轨迹**:
  - 变更文件：`frontend/src/lib/tagPlaceStore.ts`、`frontend/src/lib/tagPlaceStore.test.ts`、`frontend/src/lib/tagPlaceConstellation.test.ts`、`frontend/src/lib/tagNetwork.ts`、`frontend/src/components/TagPlacePopover.svelte`、`frontend/src/components/cards/{Thought,Note,Book,ChatLog,Babel}CardBody.svelte`、`frontend/src/UICard.svelte`、`frontend/src/components/CosmicStage.svelte`、`frontend/src/App.svelte`。
  - 未改动 `DiaryCardBody.svelte`、`DiarySpatiotemporalBar.svelte`、`diaryElements.ts`、`markdownHighlight.ts`。
  - 同步状态：PVE `/root/Projects/Finnegan` ⇄ Mac `/Users/kael/Projects/Finnegan` 已通过 Mutagen 同步（待公主确认打包安装）。
