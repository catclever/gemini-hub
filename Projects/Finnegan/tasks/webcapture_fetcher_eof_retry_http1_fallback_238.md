---
id: webcapture_fetcher_eof_retry_http1_fallback_238
title: 修复 webcapture Jina Reader 请求偶发 EOF 并增加 HTTP/1.1 重试降级
status: completed
priority: high
tags:
- bugfix
- webcapture
- network
session: conversation://e6fbcc67-6293-413a-b45b-48412749ee26
---

## 需求目标
修复 macOS 桌面长驻场景下 Jina Reader 请求复用了失效连接池/HTTP2 流导致的 `Get "https://r.jina.ai/...": EOF` 问题。

## 改动摘要
- `core/webcapture/fetcher.go`: 为 `NewFetcher` 隔离独立短连接 `http.Transport`（`DisableKeepAlives: true` + 显式拨号/TLS/响应头超时），不再复用全局 `http.DefaultTransport`；增加最多 3 次瞬态网络错误（`EOF` / `unexpected EOF` / `connection reset`）自动退避重试，重试时切换纯 HTTP/1.1 传输并在最后一次尝试对 Gemini 分享域名移除 `X-Wait-For-Selector`。
- `core/webcapture/fetcher_test.go`: 新增 `TestFetcher_RetryOnTransientEOF` 与 `TestFetcher_DefaultTransportIsolation`。

## 验证结论
1. **质量验证（PVE 实测）**：
   - `go test -v ./core/webcapture/...`：全包 100% 通过（`ok Finnegan/core/webcapture 0.721s`），覆盖 `TestFetcher_RetryOnTransientEOF` 与 `TestFetcher_DefaultTransportIsolation`。
2. **交付追踪**：
   - 已同步 PVE 并重新执行 `./scripts/build_finnegan.sh --all --install` 安装更新至 `/Applications/Finnegan.app`。
