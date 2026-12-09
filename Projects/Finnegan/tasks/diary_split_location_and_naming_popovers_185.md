---
id: diary_split_location_and_naming_popovers_185
title: 拆分日记地点选择/搜索面板与独立命名/重命名弹窗交互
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
1. **后端支持据点原地重命名 (`modules/geo/places.go`, `module.go`, `diaryGeo.ts`)**:
   - 新增 `RenamePlace(dataDir, placeID, newName)` 并在 `GeoModule.ExecuteAction` 注册 `rename_place` 动作，只更新名称与 `LastUsedAt`，完整保留原有 `ID`、经纬度坐标与行政区 `Region`。
   - `diaryGeo.ts` 新增 `renameSavedPlace(placeId, name)` 前端桥接方法。
2. **拆分位置双面板与左右键交互 (`DiarySpatiotemporalBar.svelte`)**:
   - **左键单击 `📍 地点`（选择/搜索面板）**：默认展示干净的「常用据点」与「附近地标」列表，顶栏带 `[↻]` 定位刷新与 `[+ 搜索]` 入口（列表为空时直接进入搜索视图）；搜索视图支持 `[←]` 返回、输入搜索并在点选地理结果后立即绑定坐标+刷新天气，随后自动切入命名面板。
   - **右键 `📍 地点`（独立命名/重命名面板）**：当前为已有据点时调用 `renameSavedPlace` 原地重命名；为未保存定位点/搜索点时弹出「存为常用据点」（支持 `仅本次使用` / `存为据点`）；若无有效坐标则自动引导进入搜索视图先选坐标，彻底避免空壳无坐标据点。

## 验证结论
- `GOCACHE=/tmp/finnegan-gocache go vet . ./modules/geo/... ./modules/diary/...` → 退出码 0，无警告。
- `GOCACHE=/tmp/finnegan-gocache go test -count=1 -v ./modules/geo/... ./modules/diary/...` → `Finnegan/modules/geo` 12/12 PASS（含新增 `TestRenamePlace`），`Finnegan/modules/diary` 4/4 PASS。
- `cd /Users/kael/Projects/Finnegan/frontend && node --test src/lib/diaryGeo.test.ts src/lib/diaryScroll.test.ts` → 16/16 PASS，0 fail，0 skipped。
- `cd /Users/kael/Projects/Finnegan/frontend && npm run check` → `DiarySpatiotemporalBar.svelte` 与 `diaryGeo.ts` 零报错零警告。
- 遵守 IRON_RULES PVE-Native 规范，未在 Mac 本地执行 `wails build` 或启动 `wails dev`。
