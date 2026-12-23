---
id: gemini_share_empty_shell_nocache_fix_239
title: 修复 Gemini 分享链接因 X-Wait-For-Selector 与缓存空壳退化为 Google apps
status: completed
priority: high
tags:
- bugfix
- webcapture
- gemini
session: conversation://e6fbcc67-6293-413a-b45b-48412749ee26
---

## 需求目标
修复抓取 `share.gemini.google` 时因 `X-Wait-For-Selector: share-viewer, main` 过早截屏以及 Jina 缓存空壳导致解析结果退化为 `# note\n\nGoogle apps` 的问题。

## 根因
- 实测 Jina Reader 收到 `X-Wait-For-Selector: share-viewer` 会在空 `<share-viewer>` 外壳挂载瞬间（Boq RPC 数据未到达）返回 HTTP 200 空壳（仅含 `[Sign in]` 与 `Google apps`，总长 624~668 字节），绕过了 `len(rawBody) < 30` 检查。
- `extractor.go` 未过滤 Jina `Warning:` 头、`Google apps` / `Google 应用` 及空 Google 产品图标链接，且缺少未水合空壳拦截。

## 改动摘要
- `core/webcapture/fetcher.go`: 移除 Gemini 分享域名上的 `X-Wait-For-Selector`，重试时附加 `X-No-Cache: true`；检测到 `IsIncompleteGeminiShell` 时自动重试刷新缓存，若仍为空壳则返回 `ErrEmptyContent`。
- `core/webcapture/extractor.go`: 过滤 `Warning:` 头、`Google apps` / `Google 应用` 与 `google.com/intl/.../about/products` 空链接；新增 `IsIncompleteGeminiShell`。
- `core/webcapture/pipeline.go`: `processContentAsNoteWithContext` 在调用 LLM 提炼前拦截空壳与空正文。
- `core/webcapture/fetcher_test.go`: 更新 `TestFetcher_GeminiShareSPAHeaders`、`TestFetcher_RetryOnTransientEOF`，新增 `TestFetcher_RetryOnCachedIncompleteGeminiShell`。

## 验证结论
1. **质量验证（PVE 实测）**：
   - `go test -v ./core/webcapture/...`：全量通过（`ok Finnegan/core/webcapture 1.623s`），覆盖 `TestFetcher_RetryOnCachedIncompleteGeminiShell` 与 `TestFetcher_GeminiShareSPAHeaders`。
   - 真实 Jina 对照实验：`X-Wait-For-Selector: share-viewer` 仅返回 1,121 字符空壳，移除后加 `X-No-Cache: true` 返回 4,913 字符完整对话（6.82s）。
2. **交付追踪**：
   - 已同步 PVE 并重新执行 `./scripts/build_finnegan.sh --all --install` 安装至 `/Applications/Finnegan.app`。
