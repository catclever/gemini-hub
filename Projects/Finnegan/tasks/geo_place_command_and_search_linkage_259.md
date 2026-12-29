---
id: geo_place_command_and_search_linkage_259
title: 注册 /place 命令并接入 SearchLocalCards 标签→地点检索联动
status: in_review
priority: high
tags:
- geo
- backend
- search
- command
session: conversation://e4ee84da-7526-4a56-96c7-328c4fe3bcba
---

## 目标
在 `geo` 模块注册 OmniBar `/place` 命令，并在本地搜索 `SearchLocalCards` 中接入「普通卡片手工 `#标签` → 绑定地点 `Place`」反向扩展检索（如搜「静安」命中打了 `#he-cafe` 的灵感卡），不改动日记时空栏与 `::元素`。

## 具体要求
1. `modules/geo/module.go`:
   - `GetCommands()` 注册 `/place` 命令（`ID: "geo:place"`, `Trigger: "place"`, `Namespace: "geo"`, `IsPrimary: true`, `Description: "管理标签与地点（Place）绑定"`, `Params: [{ Name: "query", Type: module.ParamTypeText }]`）。
   - `ExecuteCommand`: 对 `"geo:place"` 返回 `map[string]interface{}{"openPlaceManager": true, "query": strings.TrimSpace(query)}`（兼容 `content`/`text`/`query` 字段）。
   - 新增导出方法 `(m *GeoModule) DataDir() string`（返回 `m.config.DataDir`），供同进程 `app_search_cmd.go` 使用准确配置目录读取 `places.yml`。
2. `app_search_cmd.go` (`SearchLocalCards`):
   - 从 `module.GetRegistry()["geo"]` 获取 `DataDir()`（若不存在则传 `""`），调用 `geo.ListTagPlaces(dataDir)` 构建本次查询的 `normalizedTag -> geo.Place` 映射。
   - 仅收集每张卡片的 `c.Tags` 与 `c.Keywords` 中带 `*` 后缀的手工标签（严格排除日记 `elements` 与无 `*` AI 词），归一化后匹配绑定地点，将 `Name`、`Region`、`Landmark`、`Address` 临时追加到该卡片搜索副本的 `kw["object"]` 中（不改动原卡片）。
   - 注意去重与空值检查，无绑定时零开销。
3. 单测 `tag_place_search_test.go`（`package main`）:
   - 使用 `t.TempDir()` 与临时 `places.yml`，验证绑定 `#he-cafe` → `He Cafe`（`Region: "上海 静安"`, `Landmark: "静安寺"`, `Address: "南京西路1600号"`）后，搜索 `"静安"` / `"静安寺"` / `"南京西路"` 能命中打了 `he-cafe*` 手工标签的灵感卡；未绑定标签的卡片与仅含无 `*` AI 词的卡片不会被误匹配。
   - 在 `modules/geo/tag_places_test.go` 补充 `GetCommands()` 包含 `geo:place` 与 `ExecuteCommand("geo:place", ...)` 返回 `{openPlaceManager: true, query}` 的测试。

## 验证命令
`go test -count=1 -v ./modules/geo/... && go test -count=1 -v . -run 'TestTagPlace' && go vet ./modules/geo/...`

## 验证结论
- **质量验证（PVE 单测与静态检查，直接复用 PVE dev 单次执行证据）**:
  - `go test -count=1 -v ./modules/geo/...` — **PASS**（20/20 passed，`ok Finnegan/modules/geo 0.560s`，含 `TestGeoModulePlaceCommand`）
  - `go test -count=1 -v . -run 'TestTagPlace'` — **PASS**（1/1 passed，`ok Finnegan 0.024s`，`TestTagPlaceSearch_SearchLocalCardsExpansion`）
  - `go vet ./modules/geo/...` — **PASS**（exit code 0）
  - 信号文件 `/tmp/geo_place_link_250.signal` = `DONE`
- **交付轨迹**:
  - 变更文件：`modules/geo/module.go`、`app_search_cmd.go`、`modules/geo/tag_places_test.go`、`tag_place_search_test.go`
  - 同步状态：PVE `/root/Projects/Finnegan` ⇄ Mac `/Users/kael/Projects/Finnegan` 已通过 Mutagen 同步（待 `#260` 完成后一起验收打包）。
