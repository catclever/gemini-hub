---
id: diary_geo_locate_wind_and_timezone_fix_180
title: 修复日记模块定位卡死、补齐大风天气判定与本地时区一致性
status: completed
priority: high
tags:
- diary
- geo
- weather
- timezone
- bugfix
session: c1672485-6e37-4151-b40f-453866902a63
---

## 变更摘要
1. **定位卡死根本修复 (DiarySpatiotemporalBar + modules/geo + Darwin Plist)**:
   - 修复 `DiarySpatiotemporalBar.svelte` 中 `formatLocationDisplay` 未传参跟踪 `isResolvingContext` 的 Svelte 4 响应式滞留问题，并使用 `try/finally` 与 1.5s 浏览器超时守卫避免 WKWebView 定位阻塞。
   - 在 `modules/geo` 新增多级定位 `DetectCurrentLocation`（`locate_darwin.go` macOS CoreLocation 安全守卫 + `locate_other.go` 非 macOS stub + `locate.go` 高德 IP / 免 Key GeoIP 级联兜底），并支持无坐标时手动命名与全部历史地点 `list_all_places` 展示。
   - 在 `places.go` 补充 `LandmarkCandidate` 的 `lat/lng` 及更完整的 OSM 地址回退链（新增 `city_district`/`district`/`county`/`state`），在 `module.go` 将 `resolve_context` 返回的 `location` 构造为兼容 `app_capture.go` 的 `map[string]interface{}`。
   - 在 `build/darwin/Info.plist` 与 `Info.dev.plist` 增补 `NSLocationWhenInUseUsageDescription` 与 `NSLocationUsageDescription`。
2. **大风天气支持与双态联动徽章**:
   - `modules/geo/weather.go` 在非降水/雾/雷雨天气码（`WMO 0~3`）下引入 `windspeed_10m` 判定：`>= 39 km/h` 判为「大风」（icon: `wind`），`>= 29 km/h` 判为「劲风」（icon: `wind`）。
   - `diaryGeo.ts`、`TimeWeatherEmblem.svelte`、`DiaryCardBody.svelte`、`diaryScroll.ts`、`card.ts` 补齐风速类型、大风/劲风时象文案、实例隔离 SVG `<defs>` ID、浅色天空下清晰的阴影双层风纹气流，并将散落态/聚焦态日记卡片接入 `<TimeWeatherEmblem>`；`DiarySpatiotemporalBar.svelte` 在切换小时与时空穿梭时始终刷新天气。
3. **本地时区全链路一致**:
   - `app_capture.go` `CaptureDiary` 将解析的 `createdAt` 转为 `.Local()`，`weather:` Frontmatter 补写 `wind_speed_kmh` 并支持内部 struct fallback；`modules/geo/weather.go` 历史归档查询对齐 UTC 日界并输出本地 RFC3339 `observed_hour`；`modules/diary/temporal_search.go` 优先按 `time.RFC3339` 解析 `observed_hour`。

## 验证结论
- 质量验证（沙箱内执行）：
  - `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...` → 退出码 0，无警告。
  - `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...` → `Finnegan/modules/geo` 5/5 PASS（含新增 `TestMapWMOCodeToCondition_WindPriority`、`TestListAllPlacesAndLandmarkJSON`），`Finnegan/modules/diary` 4/4 PASS（含新增 `TestFilterDiaryCards_RFC3339ObservedHourFallback`）。
  - `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 14/14 PASS，0 fail，0 skipped。
  - `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte`、`TimeWeatherEmblem.svelte`、`diaryGeo.ts` 均 0 error 0 warning（`DiaryCardBody.svelte` 原先 `observedHour` 类型报错已消除）。
- 注意：未在 Mac 本地执行 `wails build` / `wails dev`（遵守 IRON_RULES PVE-Native 规范）。
