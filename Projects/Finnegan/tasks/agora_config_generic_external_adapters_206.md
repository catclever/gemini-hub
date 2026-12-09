---
id: agora_config_generic_external_adapters_206
title: Agora v1.1 全局配置驱动、通用 URL 引擎与独立外部适配器协议
status: completed
priority: high
tags:
- agora
- plugin
- config
- discourse
- web
- external-adapter
session: 17221484-dc8d-4852-840e-57ae129e31f2
---

## 目标
升级 `agora.plugin` 至 v1.1.0，在保持 Host Freeze v1.1 宿主零改动的前提下：
1. 全面接入全局 `<home>/.finnegan/config.yml` `agora:` 配置块（支持 `/reload` 热重载，`ranking` 排序/时间窗/字数阈值、`sources` 配额/开关/凭证、`llm_id`/`model`、`enable_grounding`、`translate_to_chinese`、`jina_api_key`）。
2. 内置两套通用 URL 引擎：`type: discourse`（`/search.json` + `/t/<id>.json` 结构化原评，支持 Grounding 回退）和 `type: web`（Gemini Search Grounding `thinkingLevel: low` + 重定向解析 + HTML `<title>`/`meta` 水合 + Jina Reader 原评逐字摘录与防幻觉校验）。
3. 内置独立外部适配器 2-动词 JSON 协议：`type: exec`（本地脚本/二进制 stdio JSON）与 `type: http`（远程/本地 HTTP POST JSON），支持 `action: "search" | "comments"`。
4. 为 Gemini REST 请求增加 HTTP 429 多 Key 自动故障转移（在未显式固定 `llm_id` 时依次切换备用 Gemini Key）。
5. 同步补充 `finnegan.example.yml` 第 9 节 `agora:` 完整示例与注释。

## 变更文件
- `plugins/agora/config.go`（新增）
- `plugins/agora/adapter_discourse.go`（新增）
- `plugins/agora/adapter_web.go`（新增）
- `plugins/agora/adapter_external.go`（新增）
- `plugins/agora/grounding.go`（更新：low thinking、429 多 Key 故障转移、redirect 解析）
- `plugins/agora/adapter_hn.go`（更新：接入 `RankingConfig` 与 `SourceID`/`SourceType`）
- `plugins/agora/adapter_v2ex.go`（更新：接入 `RankingConfig` 与 `SourceID`/`SourceType`）
- `plugins/agora/main.go`（更新：v1.1.0 多源并发调度、配额轮询与 `fetch_comments` 多引擎分发）
- `plugins/agora/agora_test.go`（扩展至 13 个单测）
- `finnegan.example.yml`（新增第 9 节 `agora:` 示例配置）
- 已部署二进制：`/Users/kael/Documents/Finnegan/.finnegan/plugins/agora.plugin`

## 验证结论
1. **质量验证（单测、全量构建与实时端到端验证）**：
   - `go test -v ./plugins/agora/...`：**13/13 PASS**（耗时 1.708s），覆盖默认/显式 YAML 配置解析、`liveliness`/`comments`/`points`/`recency` 排序与多源配额去重轮询、`discourse` 搜索与原评、`web` 低思考 Grounding 与防幻觉过滤、`exec`/`http` 外部适配器 2 动词协议、HTTP 429 自动故障转移及多源 CLI 端到端流式输出。
   - `CGO_ENABLED=0 GOCACHE=/tmp/gocache go build -o /tmp/agora.plugin ./plugins/agora && GOCACHE=/tmp/gocache go build ./...`：**exit 0**，全部 Go 包构建通过。
   - 实时端到端验证（`verify_agora_v2.go`，免指定 `llm_id`，同时配置 `hn` + `v2ex` + `web: https://sspai.com`）：
     - 自动从触发 HTTP 429 的 `default` Key 故障转移至可用 Gemini Key；
     - `/agora` 一次返回 6 张均衡卡片（2 HN + 2 V2EX + 2 少数派 `sspai.com/post/110888` & `sspai.com/post/102689`），正确水合中文标题；
     - 对 `https://sspai.com/post/110888` 执行 `fetch_comments`，通过 Jina Reader 成功提取 4 条真实少数派网友逐字原评（`@mayuzumi`、`@JasonLI`、`@厉阳` 等）。
2. **交付状态**：
   - 已构建并替换部署至 `/Users/kael/Documents/Finnegan/.finnegan/plugins/agora.plugin`（manifest `version: "1.1.0"`）；已通过 `finnegan.example.yml` 提供完整配置模板，未修改用户个人 `.finnegan/config.yml`。
