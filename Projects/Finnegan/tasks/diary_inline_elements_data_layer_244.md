---
id: diary_inline_elements_data_layer_244
title: 实现日记内部属性 ::元素 轻量提取与 frontmatter elements 持久化数据层
status: completed
priority: high
tags:
- diary
- backend
- data-layer
session: conversation://e4ee84da-7526-4a56-96c7-328c4fe3bcba
---

## 目标
实现日记模块内部属性 `elements` 的后端数据层：解析日记正文中的轻量行内标记 `::元素`（截止到下一个空格，剥离尾部标点），持久化到日记卡 frontmatter 的 `elements:` 字段并通过 Finnegan 既有 `Card.Meta` 机制无损透传，与 `#标签` / `keywords` / `excerpts`（语丝 `==...==`）彻底隔离。

## 具体要求
1. `modules/diary/elements.go`:
   - 新增 `NormalizeElementKey(el string) string`：去首尾空白、去前导 `::`、剥离尾部常见标点（`.,!?;:，。！？、；：）)】」』》"'”’`）、转小写。
   - 新增 `ExtractInlineElements(content string) []string`：
     - 跳过开头 YAML frontmatter（`---...---`）、围栏代码块（```` ``` ```` / `~~~`）与行内反引号（`` `...` ``）。
     - 前导边界必须是行首、空白字符，或中文/开括号/标点；不得紧贴字母、数字、`_`、`.`（避开 `std::vector`、`foo::bar`、`.card::before`）。
     - `::` 后不得紧跟 `:`、`/` 或空白（避开 `:::`、`::/`、空 `:: `）。
     - 截取至下一个空白字符，剥离尾部常见标点；跳过空串；保留首次出现顺序，按 `NormalizeElementKey` 去重。
   - 新增 `MergeElements(existing, extracted []string) []string`：合并已有与提取的元素，保持首次出现顺序并按归一化键去重。
2. `app_capture.go`（`CaptureDiary`）:
   - 正文保留 `::元素` 原文不剥离。
   - 提取 `diary.ExtractInlineElements(cleanBody)`，若与显式传入的 `meta["elements"]` 合并后非空，则写入 `meta["elements"]`（随后经现有 `extraMeta` 自动序列化进 frontmatter `elements:` 并透传到 `EventThoughtCaptured`）。
3. `storage.go`（`ParseCardBundle`）:
   - 保持 `elements` **不在** `coreKeys` 中（继续走 `card.Meta["elements"]` 无损透传，不污染核心 `Card` 结构体）。
   - 对 `card.Type == CardTypeDiary`，在只读解析时合并 `diary.ExtractInlineElements(card.Content)` 到 `card.Meta["elements"]`（若非空），确保外部编辑器改动 `::元素` 后热重载也能实时同步。
4. `modules/diary/elements_test.go`:
   - 覆盖中英文 token（`::保温杯`、`::AeroPress`、`::he-cafe`）、尾部标点剥离（`::保温杯，`、`::保温杯。`、`::保温杯）`）、行首与同行多元素、`std::vector` / `foo::bar` / `.card::before` / `https://...` / `:::` / `::/` / 空 `:: ` 过滤、frontmatter/围栏代码块/行内反引号跳过、去重保序、`NormalizeElementKey`、`MergeElements`。

## 参考规范
- `modules/diary/elements.go`、`app_capture.go`（`CaptureDiary`）、`storage.go`（`ParseCardBundle`）
- 严禁修改 `core/keywords/`、`core/line/` 或前端文件；不写入 `tags` / `keywords`。

## 验证命令
`go test ./modules/diary/... && go test . -run TestDiary`（或无匹配测试时 `go test ./modules/diary/... && go vet .`）

## 验证结论
- **质量验证（PVE 单测与静态检查，直接复用 PVE dev 单次执行证据）**:
  - `go test -count=1 -v ./modules/diary/...` — **PASS**（`ok Finnegan/modules/diary 0.006s`，全部 16 个测试含子测试通过）
  - `go test -count=1 -v . -run 'TestDiaryElements|TestDiary'` — **PASS**（`ok Finnegan 0.008s`，2/2 通过：`TestDiaryElements_ParseCardBundle_DiaryAndNonDiaryIsolation`、`TestDiaryElements_CaptureDiary_PreservesBodyPersistsYAMLAndEmitsEvent`）
  - `go vet ./modules/diary/...` — **PASS**（exit code 0）
  - 信号文件 `/tmp/diary_inline_elements_data_layer_244.signal` = `DONE`
- **交付轨迹**:
  - 变更文件：`modules/diary/elements.go`、`modules/diary/elements_test.go`、`app_capture.go`、`storage.go`、`diary_elements_storage_test.go`（未改动 `core/keywords/`、`core/line/`、`modules/geo/`、`frontend/`）
  - 同步状态：PVE `/root/Projects/Finnegan` ⇄ Mac `/Users/kael/Projects/Finnegan` 已通过 Mutagen 同步（工作区未提交，待公主验收后决定提交）
  - PVE 会话：`[Finnegan] dev-diary_inline_elements_data_layer_244`（2h warm period）

- **macOS 本地打包与安装**：
  - 已随 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）重新打包、`"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
