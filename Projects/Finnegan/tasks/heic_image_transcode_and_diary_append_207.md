---
id: heic_image_transcode_and_diary_append_207
title: HEIC/HEIF 自动转码支持与日记聚焦态事后补图
status: completed
completed_at: 2026-12-04T03:09:13.022Z
priority: high
tags: []
session: conversation://a14aa0b0-aaaa-4974-801d-afd20d8ced36
---

# HEIC/HEIF 自动转码支持与日记聚焦态事后补图

## 任务目标与背景
1. 方案 A（HEIC/HEIF 自动转码为 JPEG）：
   - 新增纯 Go 工具 `core/imgutil/heic.go`（含 ISO-BMFF ftyp 魔数检测与 AVIF 防误判、`sips`/`heif-convert`/`magick`/`convert`/`ffmpeg` 降级转码链、Base64/MIME 解析）。
   - 修复 `core/keywords/engine.go:60` 与 `plugins/curio/vision.go:264` 中 `genai.ImageData` 传入完整 MIME 导致的 `"image/image/..."` 双重前缀 Bug；补充 `.heic`/`.heif` MIME 映射（含 `main.go` `getContentType`）。
   - `app_capture.go` 更新 `saveAssetImages` 与 `CaptureModuleCard`，新增 `NormalizeImageForPreview` 与 `AppendCardImages` Wails 绑定。
   - `plugins/curio`（`CGO_ENABLED=0` 零内部包依赖）同步新增 `heic.go` 并适配 UI capture 与 `/curio <path>`。
   - 前端 `OmniBar.svelte` & `WritingPaper.svelte` 放行 `.heic`/`.heif` 拖放/粘贴，经 `NormalizeImageForPreview` 转码后在 `AttachmentTray` 稳定预览。
2. 日记聚焦态事后补图：
   - 新增 `core/keywords/frontmatter.go` 的 `AppendImagesToMarkdown` 无损写回 YAML `images:`。
   - `DiaryCardBody.svelte` 聚焦态段落支持 `+ 配图` 选图与直接拖图追加，自动转 JPEG、防误触 `dblclick` 打开编辑器并即时刷新界面。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（PVE `dev` 单次实测）**：
   - `go test -v ./core/imgutil ./core/keywords ./plugins/curio && go test ./...`：全部 PASS（`Finnegan/core/imgutil` 4 tests PASS、`Finnegan/core/keywords` PASS、`Finnegan/plugins/curio` 8 tests PASS、`Finnegan` 主包 PASS，0 failures）。
   - `CGO_ENABLED=0 go build -o /tmp/curio_verify.plugin ./plugins/curio`：退出码 0，静态编译通过。
   - `cd frontend && node --test src/lib/imageInput.test.ts src/lib/time.test.ts && npm run build`：`node --test` 42 tests / 9 suites 全部 PASS（0 fail），`vite build` 成功（115 modules transformed）。
   - `wails build -tags webkit2_41`：Linux Wails 全量构建通过（已同步生成前端 Wails 绑定）。
2. **交付与环境流向**：
   - PVE 会话 `[Finnegan] dev-heic_image_transcode_and_diary_append_207` 返回 `DONE`。
   - 已执行 `mutagen sync flush Finnegan` 将 PVE 全部改动同步至 Mac 本地 `/Users/kael/Projects/Finnegan` 工作区（暂未提交 Git，待公主体验确认后再提交并重编 Mac `Finnegan.app` 与 `curio.plugin`）。
