---
id: thought_image_timestamp_213
title: 灵感卡按最新图片/截图时间锚定卡片创建时间
status: completed
priority: high
tags:
- thought
- omnibar
- timestamp
- image
session: cc84a5e5-50e7-4999-a88e-c2901b0b6666
---

## 需求目标
优化灵感卡（`CardTypeThought` / `type: thought`）录入逻辑：当附带截图/图片时，支持自动提取图片时间（多张图取最新一张），将该时间作为灵感卡 frontmatter 中的 `created` 时间，并在 OmniBar 提供轻提示与一键切回「此刻」的能力。

## 已确认产品规则
1. **触发范围与前端轻提示**：所有附带图片均提取时间（仅作用于普通灵感卡模式，不影响 `note` / `chat_log` / `diary` / `book` / 插件卡）；当识别出的最新时间早于当前时间（如超过 1 分钟）时，在 OmniBar 附件区展示轻提示（显示识别时间），并允许用户一键切回「此刻」或再次恢复图片时间。
2. **多图取最新（混合剪贴板图规则）**：所有附带图片共同参与 `max` 比较；无法解析出历史时间的纯剪贴板现截图（无 EXIF / 无文件名日期 / 刚生成的 `lastModified`）视为当前时间参与比较，因此“旧截图 + 刚剪贴板截的图”取最新 = 当前时间；“多张旧截图”取最新 = 最新那张截图的时间。
3. **落盘文件名保持不变**：`Scattering/` 下落盘文件名（`YYYYMMDD-HHMM-<slug>.epiphany.md`）继续保留实际录入时间 `now`，**仅将 frontmatter 中的 `created:` 与 `CapturedAt` 设为解析出的图片时间**（`updated:` 仍保持实际录入时间 `now`）。

## 技术实现要点
1. **Go 纯算法提取模块 (`core/imgutil/timestamp.go` + `timestamp_test.go`)**
   - 三层优先级提取：`EXIF/PNG元时间`（JPEG APP1 Exif `DateTimeOriginal`/`DateTimeDigitized`/`DateTime` + OffsetTime、PNG `eXIf`/`tEXt`/`iTXt` XMP、WebP `EXIF`、HEIC/HEIF Exif box） > `文件名时间戳解析`（macOS 中英文截图 `截屏YYYY-MM-DD HH.MM.SS` / `Screenshot YYYY-MM-DD at ...` / 含窄不换行空格 AM/PM、手机/微信/Snipaste 常见 `YYYY-MM-DD` 与 `YYYYMMDD_HHMMSS` 格式） > `文件 lastModified` 兜底。
   - 合理性过滤：拒绝 `< 2000-01-01` 或 `> now + 5m` 的异常时间。
   - 多图汇聚 `ResolveLatestImageTimestamp`：每张图未解析出时间则按 `now` 参与 `max`。
2. **Wails 后端契约与落盘 (`app.go`, `app_capture.go`)**
   - `ImagePayload` 新增 `LastModified int64 \`json:"lastModified,omitempty"\``。
   - 新增 Wails 方法 `ExtractImageTimestamp(img ImagePayload) ImageTimestampResult`，供前端附件添加时实时解析（HEIC 需在原图转换前提取，确保不丢 EXIF）。
   - 新增 Wails 方法 `CaptureThoughtWithOptions(text string, images []ImagePayload, sourceURL string, createdAt string, useCurrentTime bool) (string, error)`（保持 `CaptureThought` / `CaptureThoughtWithImages` / `CaptureThoughtWithSource` 完全向后兼容）。
   - `captureThoughtInternal` 中：文件名用 `now`，frontmatter `created` 与 `EventThoughtCapturedData.CapturedAt` 用解析后的 `cardCreatedAt`，`updated` 用 `now`。
3. **前端四层解耦 (`frontend/src/`)**
   - `frontend/src/lib/imageInput.ts`：定义 `AttachedImage` 与带 `lastModified` 的 `ImagePayloadInput`，保留 `file.name` / `file.lastModified` / `ext` 与后端识别结果 `detectedAt` / `timestampSource`。
   - `frontend/src/lib/imageTimestamp.ts` + `imageTimestamp.test.ts`：纯函数计算多图有效时间、是否回溯（`> 60s`）及友好时间格式化。
   - `frontend/src/components/omnibar/AttachmentTray.svelte` & `OmniBar.svelte`：在普通灵感卡模式下展示紧凑轻盈的时间胶囊提示 + 一键切回「此刻」/恢复切换；增删图片实时重算；清空或提交后重置覆写状态。
   - `frontend/src/App.svelte`：透传完整 `ImagePayload`（含 `name`/`ext`/`lastModified`）并调用 `CaptureThoughtWithOptions`。
   - 同步更新 Wails 前端绑定 (`frontend/wailsjs/go/main/App.js`, `App.d.ts`, `models.ts`)。

## 参考知识库
- `~/.gemini/Projects/Finnegan/kb/frontend_architecture_and_extensions.md`
- `~/.gemini/Projects/Finnegan/kb/card_lifecycle_and_gravity.md`
- `~/.gemini/Projects/Finnegan/kb/knowledge.md`

## 验收标准
- Go 单测（含 EXIF JPEG/PNG/WebP/HEIC、中英文 macOS 截图文件名、多图取最新、混合剪贴板图、未来/异常时间过滤、`CaptureThoughtWithOptions` 文件名保留 `now` 而 `created` 使用截图时间）全部通过。
- 前端 Vitest 单测（多图聚合、删除重算、剪贴板混合回退此刻、格式渲染）与前端构建（`npm run build`）通过。
- Go 全量测试与编译（`go test ./...`）通过。

## 验证结论
- **质量验证（PVE 远端单次执行证据复用）**：
  - `go test -v -count=1 ./core/imgutil/...`：10/10 通过（`ok Finnegan/core/imgutil 0.003s`，覆盖 JPEG LE/BE EXIF + OffsetTime、PNG `eXIf`/`tEXt`/`iTXt` XMP、WebP EXIF、HEIC EXIF、macOS 中英文截图名含 `\u202f` AM/PM、Snipaste/Android/微信截图名、`lastModified` 兜底、异常/未来时间拦截、多图取最新、混合剪贴板回退此刻）。
  - `go test -v -count=1 -run "TestExtractImageTimestamp_WailsAPI|TestCaptureThoughtWithImages_AnchorsCreatedAndCapturedAtToLatestImage|TestCaptureThoughtWithOptions_UseCurrentTimeOverridesImageTimestamp" .`：3/3 通过（`ok Finnegan 0.010s`，验证文件名保留实际录入时间 `now`，frontmatter `created:` 与 `EventThoughtCapturedData.CapturedAt` 使用最新图片时间，`useCurrentTime=true` 可切回此刻）。
  - `go test ./...`：全量 Go 测试退出码 0 全部通过。
  - `cd /root/Projects/Finnegan/frontend && npm test`：92 个测试套件 / 333 个单测全部通过（0 失败，0 跳过）。
  - `cd /root/Projects/Finnegan/frontend && npm run build`：`117 modules transformed`，构建成功。
- **交付轨迹**：
  - 代码已在 PVE `/root/Projects/Finnegan` 完成实现并通过 Mutagen 同步回本地 `/Users/kael/Projects/Finnegan`（未自动提交，保留工作区现有变更干净）。
  - 等待用户人工验收后标记 `completed`。
