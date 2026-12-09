---
id: diary_base_places_search_and_weather_sync_182
title: 实现日记模块常用据点记忆、地名坐标搜索与时地双维天气联动
status: completed
priority: high
tags:
- diary
- geo
- places
- search
- weather
session: c1672485-6e37-4151-b40f-453866902a63
---

## 变更摘要
1. **常用据点记忆 (`modules/geo/places.go`, `module.go`)**:
   - `Place` 新增 `LastUsedAt` 与 `Address` 字段；修复 `loadPlaces` 多 `dataDir` 路径缓存键问题并确定性排序 `places.yml`。
   - 新增 `CreatePlaceWithAddress`、`TouchPlace`、`DeletePlace`、`GetLastUsedPlace`，并在 `module.go` 暴露 `touch_place`、`delete_place`、`search_places`。
   - `resolve_context` 在未显式传入坐标且未触发 `forceRelocate` 时优先复用最近一次使用的常用据点（0ms 响应，彻底避免桌面端 IP 飘移）并按该据点真实经纬度拉取天气。
2. **地名关键词检索真实经纬度 (`modules/geo/place_search.go`, `locate.go`, `locate_darwin.go`)**:
   - 新增 `SearchPlacesByQuery`：支持高德文本搜 POI（若配 `amap_api_key`，自动做 `GCJ-02 → WGS-84` 纠偏）、Google Places Text Search（若配 `google_api_key`），以及免 Key 的 OpenStreetMap Nominatim + Open-Meteo Geocoding 双引擎兜底并去重合并。
   - `locate.go` 与 `locate_darwin.go` 拆分被动快速定位（2s 上限）与显式重定位（12s 授权窗口）。
3. **「时间 × 地点」双维全联动天气 (`card.ts`, `diaryGeo.ts`, `DiarySpatiotemporalBar.svelte`, `OmniBar.svelte`)**:
   - 新增 `fetchDiaryWeather`、`searchGeoPlaces`、`touchSavedPlace`、`deleteSavedPlace` 前端桥接。
   - `DiarySpatiotemporalBar.svelte` 移除耗时 1.5s 的无用 `navigator.geolocation` 探测，内置统一并发安全（`weatherReqSeq` 序号防乱序）的 `syncWeatherForCurrentSelection()`：无论是翻小时、时空穿梭、点「此刻」、切换常用据点、搜地名点选候选、选取地标还是存为新据点，均立即重算对应坐标与时刻的天气并更新时象徽章；下拉面板支持「🔍 搜索城市 / 商圈 / 地标」、「存为据点」、常用据点一键切换与 `×` 删除。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...` → 退出码 0，无警告。
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...` → `Finnegan/modules/geo` 10/10 PASS（含新增 `TestBaseStationLastUsedAndTouchAndDelete`、`TestSearchPlacesByQuery_Empty`），`Finnegan/modules/diary` 4/4 PASS。
- `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 14/14 PASS，0 fail，0 skipped。
- `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte`、`diaryGeo.ts`、`TimeWeatherEmblem.svelte` 零报错零警告，`OmniBar.svelte` 零报错。
- 遵守 IRON_RULES PVE-Native 规范，未在 Mac 本地执行 `wails build` 或启动 `wails dev`。
