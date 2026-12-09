---
id: diary_seal_registry_and_meta_capture_222
title: 实现日记样式注册机制底座、seal 协议与 CaptureDiary meta 透传
status: completed
priority: high
tags:
- diary
- seal
- phase1
- architecture
session: conversation://a0d7f401-26ec-4bf2-92db-79acc60f9b58
---

## 目标
建立日记模块一期「无预设样式注册机制 (`seal` + `DiarySealRegistry`)」的协议层、注册表引擎与后端 `CaptureDiary` 通用 `meta` 透传底座。

## 核心需求与设计约束
1. **后端 `CaptureDiary` 通用 `meta` 透传 (`app_capture.go`)**：
   - `storage.go` 的 `ParseCardFile` 已支持将非核心保留键解析到 `Card.Meta`。
   - `app_capture.go` 的 `CaptureDiary` 目前仅序列化 `location`/`weather`，需补齐通用非保留 `meta` 键（如 `seal`）向 YAML Frontmatter 的无损序列化（参考 `cards.go` lines 406-455 的保留键过滤逻辑，避免覆盖 `id`/`type`/`title`/`created_at`/`created`/`updated`/`source`/`location`/`weather`/`keywords`/`tags`/`threads`/`publish`/`images`）。
   - 同时在 `CaptureDiary` 发布的 `bus.EventThoughtCapturedData` 中填充 `Meta: extraMeta`（去除核心保留键后的副本），保证刚录入的日记卡片在前端 `cardCapture.ts` 上立刻拥有 `meta.seal` 并实时渲染印记样式。
   - 补充 Go 单测（`app_capture_diary_seal_test.go` 或对应测试文件）验证 `seal: solar_term/大雪` 的写入、Frontmatter 往返解析与保留键隔离。
2. **前端纯类型契约 (`frontend/src/types/diarySeal.ts`)**：
   - 严格遵守四层单向 DAG：`src/types/` 不得引入 `lib/` 或 `components/`。
   - 定义零预设、组件级的注册契约 `DiarySealRegistration`：
     - 身份与录入：`id`, `aliases?`, `label`, `icon`, `valueMode: 'none' | 'enum' | 'free-text'`, `options?: DiarySealOption[]`, `PickerExtraComponent?`
     - 组件级视觉渲染（日记核心不预设任何印章/题记/配色字段）：`ScatteredComponent?`, `ChapterComponent?`
     - **二期预留契约（对接 `#220` / `#221`）**：
       - `detect?: (ctx: DiaryDetectContext) => DiarySealSuggestion | null`（预留提议钩子，仅提议不自动盖印）
       - `album?: DiaryAlbumSpec`（含 `collectionTitle`, `axis: 'cycle' | 'series' | 'stream'`, `allSlots?`, `organize()`, `formatEntryAnchor?`, `NavigatorComponent?`）
   - 定义 `DiarySealHost` 能力包契约：包含 `formatAssetUrl`, `formatLocation`, `formatEntryTime`, `openEditor`, `openPhotoPicker`, `uploadingEntryId`, `dragOverEntryId`, `patchFeedback`, 以及二期 `#220` 预留的 `openAlbum?: (albumRef: DiaryAlbumRef) => void`。
3. **前端纯注册表与解析引擎 (`frontend/src/lib/diarySeal.ts` + `diarySeal.test.ts`)**：
   - 实现 `parseDiarySealRaw(raw)`（解析 `<id>` 或 `<id>/<value>`）、`formatDiarySealValue(id, value?)`、`DiarySealRegistry` 与单例 `diarySealRegistry`。
   - `resolveCardSeal(card)` 读取 `card?.meta?.seal`，支持通过注册表 `id` 或 `aliases`（如 `节气` -> `solar_term`）解析；未注册或缺失时返回 `null`（安全回退默认羊皮卷）。
   - 编写 `node --test` 单元测试覆盖解析、别名归一化、格式化、注册/注销与安全降级。

## 参考 KB
- `~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`
- `~/.gemini/Projects/Finnegan/kb/architecture_modules.md`

## 验证结论
1. **质量与功能验证**：
   - PVE 合并后单测：`go test -v -run TestCaptureDiary .` 全数通过（3 passed / 0 failed，`ok Finnegan 0.006s`）；`go test ./...` 中 `Finnegan` 主包（`33.064s`）及 `Finnegan/modules/diary`（`0.007s`）等全部通过（仅无关 `Finnegan/plugins/agora` 的 `TestGeminiKeyFailoverOn429` 受 PVE 环境变量影响失败）。
   - PVE 前端门禁：`cd frontend && npm test` 全量 42 套件 352 项用例全部通过（`# tests 352, # pass 352, # fail 0`，含新增 `diarySeal.test.ts`）；`npm run check` 中新增的 `diarySeal` 3 个文件均 0 errors。
2. **交付与环境流向**：
   - 已由 `merger` 合并至 `/Users/kael/Projects/Finnegan/`（修改 `app_capture.go`，新增 `app_capture_diary_seal_test.go`、`frontend/src/types/diarySeal.ts`、`frontend/src/lib/diarySeal.ts`、`frontend/src/lib/diarySeal.test.ts`），并通过 `mutagen sync flush Finnegan` 同步至 PVE `/root/Projects/Finnegan`。
