---
id: omnibar_url_hover_parse_inline_expansion_179
title: OmniBar 网址高亮悬停解析与原位内容展开重构
status: completed
completed_at: 2026-12-04T03:09:27.996Z
priority: high
tags:
- omnibar
- webcapture
- ux
- frontend
- backend
session: conversation://a7e1abea-c394-4fea-be6b-24785dd425cc
---

# OmniBar 网址高亮悬停解析与原位内容展开重构

## 任务目标与背景
移除 Cmd+Enter 强制解析并直接落盘的旧逻辑；在 OmniBar 与 WritingPaper 输入框实现网址镜像高亮与悬停「解析」浮层，点击后调用非落盘接口 ParseURL 将链接原位替换为对话录或笔记内容，支持解析前后自由编辑标题/正文并在提交时携带 source_url。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 实施记录
- **后端非落盘解析与来源追踪**：
  - `core/bus/bus.go` & `app.go`：扩展 `EventThoughtCapturedData.SourceURL` 与 `ChatLogCaptureResult.SourceURL`。
  - `app_webcapture.go`：新增 `URLParseResult` 与 Wails 绑定方法 `ParseURL(urlStr)`，仅执行抓取与类型路由解析，不写入磁盘文件、不发射入库事件。
  - `app_chatlog.go` & `app_capture.go`：新增 `CaptureChatLogFromSource`、`CaptureNoteWithSource`、`CaptureThoughtWithSource`，将 `source` / `source_url` 写入 YAML Frontmatter 并向下游传播（已有函数保持向后兼容委托）。
- **Wails 绑定与前端纯函数引擎**：
  - `frontend/wailsjs/go/*`：同步生成 `ParseURL`、`CaptureChatLogFromSource`、`CaptureNoteWithSource`、`CaptureThoughtWithSource` 绑定。
  - `frontend/src/lib/webcapture.ts`：新增 `extractURLSpans`（CJK/中英文标点截断、配对括号识别、多链接 occurrence 追踪）、`segmentTextByURLs` 与 `applyParsedURLToInput`（对话录与网页笔记 `:note` 原位替换展开，保留前置/后置标题与批注，支持并发输入与已删链接保护）。
  - `frontend/src/lib/cardCapture.ts`：为 `createOptimisticChatLogCard`、`reconcileChatLogCard`、`createNoteCard` 透传 `sourceUrl`。
- **OmniBar 镜像高亮与悬停解析 UI**：
  - 新增 `frontend/src/components/omnibar/UrlMirroredTextarea.svelte`：支持 `compact` 与 `paper`（含横格线对齐）双形态像素级镜像高亮层及 `getClientRects()` 坐标碰撞检测。
  - 更新 `OmniBar.svelte`、`WritingPaper.svelte`、`TopActionBanner.svelte`、`App.svelte`：移除 `Cmd+Enter` 自动解析落盘及 `capturedWebCard` 关联胶囊；在 `.omnibar-container` 外层挂载防裁切悬浮「🌐 解析 / ⏳ 解析中...」胶囊（含 160ms 悬停桥接），解析完成后原位展开正文并记录 `parsedSourceURL` 随提交入库。

## 验证结论
- **后端单测**：`go test -v -run "TestCaptureURL|TestParseURL|TestCaptureChatLogFromSource|TestCaptureNoteWithSource" .` -> **7/7 PASS** (`ok Finnegan 0.573s`)；`go test ./...` 中 `Finnegan` (9.048s)、`core/webcapture` (3.748s) 及核心与多数模块包均 `ok`（沙盒环境下 4 个含回环 TCP 测试的无关包 `atproto/*`、`bugu/llm` 因 `connect: operation not permitted` 受限）。
- **前端单测**：`npm test`（`frontend/`）-> **292 passed, 0 failed, 0 skipped**（87 suites，498.6ms，含 `src/lib/webcapture.test.ts` 全套覆盖）。
- **前端类型检查**：`npm run check`（`frontend/`）-> 本次新增与改动文件（`UrlMirroredTextarea.svelte`、`OmniBar.svelte`、`WritingPaper.svelte`、`TopActionBanner.svelte`、`App.svelte`、`webcapture.ts`）均为 **0 errors, 0 warnings**（仓库既有无关文件仍存 36 处历史错误未改动）。
