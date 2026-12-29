---
id: diary_elements_live_highlight_and_cjk_boundary_249
title: 完善日记 ::元素 中文无空格断词、写作态实时高亮与日记卡片轻渲染
status: completed
priority: high
tags:
- diary
- frontend
- backend
- highlight
session: conversation://e4ee84da-7526-4a56-96c7-328c4fe3bcba
---

## 目标
为日记 `::元素` 补齐中文无空格断词规则、OmniBar/WritingPaper 写作态镜像层实时高亮，以及日记卡片展示态轻渲染（严格保持为日记内部属性，不影响非日记卡片）。

## 具体要求
1. **后端中文友好边界** (`modules/diary/elements.go` & `modules/diary/elements_test.go`)：
   - 前导边界：允许行首、空白、标点/符号，**以及中文汉字 (`unicode.In(r, unicode.Han)`)**；仍屏蔽 ASCII/拉丁字母、数字、`_`、`.`、`:`、`/`（确保 `std::vector`、`foo::bar`、`.card::before`、`https://...`、`:::` 均不匹配）。
   - 终止边界：遇到空白 **或** 中文句读/定界标点（`，。！？、；：（）【】「」『』《》“”‘’`）即停止；同时剥离尾部 ASCII 标点（`.,!?;:"')`）。
   - 补充测试：`今天用::保温杯，喝了热水` → `["保温杯"]`、`在::he-cafe喝了::AeroPress。` → `["he-cafe", "AeroPress"]`、`今天用::保温杯（新买的）` → `["保温杯"]`。
2. **前端纯计算引擎** (`frontend/src/lib/diaryElements.ts` & `frontend/src/lib/diaryElements.test.ts`)：
   - 导出 `DiaryElementSpan` (`{ start, end, raw, element }`)、`normalizeElementKey(el)`、`extractDiaryElementSpans(text)`，与 Go `modules/diary/elements.go` 规则 1:1 对齐（跳过开头 frontmatter、围栏代码块、行内反引号、ASCII 左边界、`:::`、`::/`）。
   - 单元测试验证与 Go 一致的用例及 UTF-16 `text.slice(start, end)` 精度。
3. **写作态实时高亮**：
   - `frontend/src/components/omnibar/UrlMirroredTextarea.svelte`：新增 `export let highlightDiaryElements: boolean = false`，在 `segments` 中合并 `diary_element` 片段，渲染 `<mark class="diary-element-highlight" data-element={seg.element}>{seg.text}</mark>`；样式严格保持 **0 padding / 0 border**（保证光标与 IME 对齐），采用温润淡青苔茶色底纹 + `inset 0 -1.5px 0` 细底线。
   - `frontend/src/components/omnibar/WritingPaper.svelte`：传 `highlightDiaryElements={isDiaryFormat}`。
   - `frontend/src/components/OmniBar.svelte`：传 `highlightDiaryElements={isDiaryFormat && !commandSelectMode && !commandParamMode}`。
4. **卡片展示态轻渲染（仅日记内部）**：
   - `frontend/src/lib/markdownHighlight.ts`：`MARKDOWN_DOMPURIFY_CONFIG.ADD_ATTR` 增加 `'data-element'`；新增 `createDiaryElementExtension()`，输出 `<mark class="diary-element" data-element="..."><span class="diary-element-sigil">::</span>...</mark>`；`createMarkdownParser(activeThreads, options?: { enableDiaryElements?: boolean })` 默认 `false`。
   - `frontend/src/components/cards/MarkdownContent.svelte`：新增 `export let enableDiaryElements: boolean = false` 并透传；添加轻盈样式（及 `.diary-parchment` 适配，弱化 `::` 前缀透明度）。
   - 在全部 5 处日记视图透传 `enableDiaryElements={true}`：`DiaryCardBody.svelte`（2 处）、`DiarySegmentTimeline.svelte`、`SolarTermScattered.svelte`、`SolarTermChapter.svelte`。
   - 更新 `frontend/src/lib/markdownHighlight.test.ts` 验证默认 `false` 不转换、开启 `enableDiaryElements: true` 时正确渲染。

## 验证命令
- Go: `go test -count=1 -v ./modules/diary/... && go test -count=1 -v . -run 'TestDiaryElements|TestDiary' && go vet ./modules/diary/...`
- Frontend: `cd frontend && npx vitest run src/lib/diaryElements.test.ts src/lib/markdownHighlight.test.ts` (或仓库现有 test runner，如 `npm test -- ...`) && `npm run check` / `npm run build` (视 `package.json` scripts 而定)

## 验证结论
- **质量验证（PVE 单测与构建，直接复用 PVE dev 单次执行证据）**:
  - `go test -count=1 -v ./modules/diary/...` — **PASS**（`ok Finnegan/modules/diary 0.005s`，全部 17 个顶层测试与子测试通过）
  - `go test -count=1 -v . -run 'TestDiaryElements|TestDiary'` — **PASS**（2/2：`TestDiaryElements_ParseCardBundle_DiaryAndNonDiaryIsolation`、`TestDiaryElements_CaptureDiary_PreservesBodyPersistsYAMLAndEmitsEvent`）
  - `go vet ./modules/diary/...` — **PASS**（exit code 0）
  - `cd frontend && npm test` — **PASS**（**423 / 423 pass, 0 fail**，115 suites，含 `diaryElements.test.ts` 6/6 与 `markdownHighlight.test.ts` 8/8）
  - `cd frontend && npm run build` — **PASS**（`vite v3.2.11` 生产构建成功，145 modules transformed）
  - 信号文件 `/tmp/diary_elem_hl_249.signal` = `DONE`
- **交付轨迹**:
  - 变更文件：`modules/diary/elements.go`、`modules/diary/elements_test.go`、`frontend/src/lib/diaryElements.ts`、`frontend/src/lib/diaryElements.test.ts`、`frontend/src/lib/markdownHighlight.ts`、`frontend/src/lib/markdownHighlight.test.ts`、`frontend/src/components/omnibar/UrlMirroredTextarea.svelte`、`frontend/src/components/omnibar/WritingPaper.svelte`、`frontend/src/components/OmniBar.svelte`、`frontend/src/components/cards/MarkdownContent.svelte` 及全部 5 处日记视图（`DiaryCardBody.svelte`、`DiarySegmentTimeline.svelte`、`SolarTermScattered.svelte`、`SolarTermChapter.svelte`）。
  - 同步状态：PVE `/root/Projects/Finnegan` ⇄ Mac `/Users/kael/Projects/Finnegan` 已通过 Mutagen 同步。
  - **打包状态**：按用户指令暂不打包安装（等待用户写完日记后指令执行 `./scripts/build_finnegan.sh --all --install`）。

- **macOS 本地打包与安装**：
  - 执行 `./scripts/build_finnegan.sh --all --install`（耗时 15s，退出码 0）：主程序 `Finnegan.app`（20M）与 `curio.plugin` / `agora.plugin` 已通过 `"Finnegan Self-Signed"` 签名校验并安装至 `/Applications/Finnegan.app`。
