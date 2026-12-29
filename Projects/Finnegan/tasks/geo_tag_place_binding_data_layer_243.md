---
id: geo_tag_place_binding_data_layer_243
title: 实现 geo 模块标签与地点绑定数据层（places.yml tags 字段与 action API）
status: in_review
priority: high
tags:
- geo
- backend
- data-layer
session: conversation://e4ee84da-7526-4a56-96c7-328c4fe3bcba
---

## 目标
在独立的 `geo` 模块（不依赖 `diary`）上新增「标签 ↔ 地点（Place）」绑定数据层，复用 `~/.finnegan/places.yml` 存储，不引入 SQLite。暂不改前端 UI、不动日记时空栏、不预设联动行为（后续 UI 将支持标签旁弹窗与 OmniBar `/place` 双入口）。

## 具体要求
1. `modules/geo/places.go`:
   - `Place` 结构体新增 `Tags []string` (`yaml:"tags,omitempty" json:"tags,omitempty"`)。
   - 新增 `TagPlaceBinding` 结构体（`Tag string json:"tag"`, `Place Place json:"place"`）。
   - 新增 `NormalizePlaceTag(tag string) string`：去首尾空白、去前导 `#`、去尾部 `*`、内部连续空白转 `-`、转小写（确保 `he cafe` / `he-cafe` / `#He Cafe*` 归为同一键）。
   - 新增 `SetPlaceTags(dataDir, placeID string, tags []string) *Place`、`BindTagToPlace(dataDir, tag, placeID string) *Place`（同一归一化 tag 自动从其他地点解绑，确保 1-tag → 1-place 唯一映射、1-place → N-tags）、`UnbindTagFromPlace(dataDir, tag, placeID string) *Place`（`placeID` 为空时解绑持有该 tag 的地点）、`FindPlaceByTag(dataDir, tag string) *Place`、`ListTagPlaces(dataDir string) []TagPlaceBinding`（按归一化 tag 排序）。
   - `CreatePlaceFull` 与 `UpdatePlace` 在未传入 `tags` 时必须无损保留已有 `Tags`。
2. `modules/geo/module.go`:
   - `ExecuteAction` 新增：`bind_tag_place` (`{tag, placeId}`)、`unbind_tag_place` (`{tag, placeId?}`)、`set_place_tags` (`{placeId, tags}`)、`find_place_by_tag` (`{tag}`)、`list_tag_places`。
   - `create_place` / `update_place` 兼容可选 `tags`（`[]interface{}` / `[]string`），未传入时保留既有 `Tags`。
3. `modules/geo/tag_places_test.go`:
   - 覆盖归一化匹配（`he cafe` ↔ `he-cafe` ↔ `#He Cafe*`）、绑定与跨地点重绑唯一性、解绑（指定/不指定 `placeId`）、`SetPlaceTags`、`FindPlaceByTag`、`ListTagPlaces`、YAML 落盘回读、`CreatePlaceFull`/`UpdatePlace` 保留 `Tags` 及 `GeoModule.ExecuteAction` 分发。

## 参考规范
- `modules/geo/places.go`、`modules/geo/module.go`
- 不改动 `modules/diary/` 或前端组件。

## 验证命令
`go test ./modules/geo/...`

## 验证结论
- **质量验证（PVE 单测与静态检查，直接复用 PVE dev 单次执行证据）**:
  - `go test -v ./modules/geo/... && go vet ./modules/geo/...` — **PASS**（信号文件 `/tmp/geo_tag_place_binding_data_layer_243.signal` = `DONE`）
  - 新增/覆盖用例全部 PASS：`TestNormalizePlaceTagAndCleanDisplay`、`TestBindAndUnbindTagToPlaceUniqueness`、`TestSetPlaceTagsDeduplicationAndCrossPlaceUniqueness`、`TestListTagPlacesOrderingAndYAMLPersistenceRoundTrip`、`TestCreatePlaceFullAndUpdatePlacePreserveTagsWhenOmitted`、`TestGeoModuleExecuteActionTagPlaces`（及既有 `TestFormatRegionLabelAndPlaceRegionPersistence`、`TestRenamePlace`、`TestUpdatePlaceAndAction`）
- **交付轨迹**:
  - 变更文件：`modules/geo/places.go`、`modules/geo/module.go`、`modules/geo/tag_places_test.go`（未改动 `modules/diary/`、`frontend/`、`core/`）
  - 同步状态：PVE `/root/Projects/Finnegan` ⇄ Mac `/Users/kael/Projects/Finnegan` 已通过 Mutagen 同步（工作区未提交，待公主验收后决定提交）
  - PVE 会话：`[Finnegan] dev-geo_tag_place_binding_data_layer_243`（2h warm period）

- **macOS 本地打包与安装**：
  - 已随 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）重新打包、`"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
