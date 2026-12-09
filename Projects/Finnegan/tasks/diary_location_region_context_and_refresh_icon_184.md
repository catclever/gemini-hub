---
id: diary_location_region_context_and_refresh_icon_184
title: 补充日记地点城市区县归属展示与精简刷新定位图标按钮
status: completed
priority: medium
tags:
- diary
- geo
- places
- ux
session: c1672485-6e37-4151-b40f-453866902a63
---

## 变更摘要
1. **重定位按钮精简为紧凑刷新图标 (`DiarySpatiotemporalBar.svelte`)**:
   - 移除底部冗余的「📍 重新获取当前定位」大按钮，在顶部搜索框旁新增紧凑的 `↻` 图标按钮（悬停提示“重新获取当前定位”，定位中旋转动画）。
2. **全链路补充「城市 + 区县」区域归属 (`Region`)**:
   - `modules/geo` (`places.go`, `place_search.go`, `locate.go`, `module.go`) 在 `Place`、`LandmarkCandidate`、`PlaceSearchResult`、`DetectedLocation` 中统一提取 `region`（例如 `青岛 崂山区`、`北京 海淀区`），并在 `CreatePlaceFull` 与 `places.yml` 中持久化。
   - `cards.go`、`app_capture.go`、`app_search_cmd.go` 及自动刷新的 `wailsjs/go/models.ts` 支持读写 `location.region` 与 `location.address`，并在 `/diary` 搜索中匹配区域名。
   - 前端 `diaryGeo.ts` (`formatDiaryLocationLabel`) 与 `diaryScroll.ts` (`formatDiaryCardLocation`) 智能拼接并去重展示 `青岛 崂山区 · 中国建设银行` 与 `青岛 崂山区 · 家里书房`（OmniBar 时空栏、下拉列表副标题及散落/聚焦羊皮卷 `DiaryCardBody.svelte` 同步生效）。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...` → 退出码 0，无警告。
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...` → `Finnegan/modules/geo` 11/11 PASS（含新增 `TestFormatRegionLabelAndPlaceRegionPersistence` 与扩展 `TestCoarseIPSkipsRandomStreetFabrication`），`Finnegan/modules/diary` 4/4 PASS。
- `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 16/16 PASS，0 fail，0 skipped。
- `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte`、`TimeWeatherEmblem.svelte`、`diaryGeo.ts` 零报错零警告；`DiaryCardBody.svelte` 无新增报错。
- 遵守 IRON_RULES PVE-Native 规范，未在 Mac 本地执行 `wails build` 或启动 `wails dev`。
