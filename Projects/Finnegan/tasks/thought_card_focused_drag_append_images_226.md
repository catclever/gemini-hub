---
id: thought_card_focused_drag_append_images_226
title: 灵感卡片聚焦态拖拽追加图片支持
status: completed
priority: medium
tags: []
session: conversation://a14aa0b0-aaaa-4974-801d-afd20d8ced36
---

# 灵感卡片聚焦态拖拽追加图片支持

## 任务目标与背景
灵感卡片（type: thought）在聚焦态（focused）下支持直接往卡片内部拖入图片文件（含 HEIC/HEIF 自动转码）追加配图：
- 前端 `frontend/src/components/cards/ThoughtCardBody.svelte`：聚焦态监听 `dragover` / `dragleave` / `drop`，复用 `buildImagePayloadsFromFiles` 与 Wails `AppendCardImages`，增加临时卡片守卫（`isTemporaryCard`）、拖拽高亮提示遮罩（`松手追加配图`）、上传态（`添加中...`）及反馈提示，同时结合 `patchedImagesMap` 保证新图即时渲染并与 `card:updated` 同步。
- 后端 `app_capture.go` & `app_capture_heic_test.go`：复用现有 `AppendCardImages`，补充 `.epiphany.md` 无初始 `images` 字段灵感卡的追加单元测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证（PVE `dev` 单次实测）**：
   - `go test -v -run TestAppendCardImages . && go test ./...`：`TestAppendCardImages_DiaryFile` 与新增 `TestAppendCardImages_ThoughtFile`（验证无初始 `images:` 键的 `.epiphany.md` 灵感卡追加 HEIC 后无损生成 `images:` 并保留原 `created:` 与正文）全部 PASS，全仓库 `go test ./...` PASS（0 failures）。
   - `cd frontend && npm test && npm run build`：`node --test src/lib/*.test.ts` 359/359 tests passed across 101 suites（0 failed）；`vite build` 成功（129 modules transformed）。
   - `cd frontend && npx svelte-check --tsconfig ./tsconfig.json`：`ThoughtCardBody.svelte` 0 diagnostics（注：仓库其他既有文件存在 42 个历史遗留 `.ts` 扩展名导入/类型提示报错）。
2. **交付与环境流向**：
   - PVE 会话 `[Finnegan] dev-thought_card_focused_drag_append_images_226` 返回 `DONE`。
   - 已执行 `mutagen sync flush Finnegan` 将改动同步至 Mac 本地 `/Users/kael/Projects/Finnegan`（暂未提交 Git，待公主体验确认）。

3. **macOS 桌面端打包与安装**：
   - `./scripts/build_finnegan.sh --all --install` 执行成功（退出码 0）。
   - 主程序产物：`build/bin/Finnegan.app`（20M，production 模式），外部插件：`~/Documents/Finnegan/.finnegan/plugins/curio.plugin` 与 `agora.plugin`。
   - 已使用 `Finnegan Self-Signed` 证书完成深度签名与 `codesign --verify --deep --strict` 校验，并已更新安装至 `/Applications/Finnegan.app`。
