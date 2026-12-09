---
title: Agora (众声广场) 外部回声插件与 Host Freeze v1.1 回声底座泛化
description: Agora v1.1 众声广场插件：全局 config.yml 驱动、通用 URL 引擎 (discourse/web)、独立外部适配器
  2-动词协议 (exec/http) 与 Gemini Grounding/429 故障转移架构文档
date: '2026-11-25'
---

# Agora (众声广场) 外部回声插件与 Host Freeze v1.1 回声底座泛化

## 1. 架构定位
`agora` 是 Finnegan Host Freeze 体系下的独立外部单文件插件（`plugins/agora/` -> `<home>/.finnegan/plugins/agora.plugin`，v1.1.0），与 `/bugu`（冷清深网长文）、`/bsky`（ATProto 个人双向社交）形成三足鼎立，定位为**纯只读的高热社区真实原评源**（珊瑚暖橙 `#fb7185`）：
- **零发布**：不接入手写/自动发帖，仅负责拉取高热论坛讨论帖与网友真实原话，支持附着母卡收录并写批注。
- **零内网依赖**：不依赖 `172.16.51.7` 或 SearxNG。
- **全局配置驱动与解耦架构**：作为「广场总调度器」，通过 `<home>/.finnegan/config.yml` 的 `agora:` 段驱动排序、配额、通用 URL 源与独立外部适配器，修改后执行 `/reload` 热重载生效，无需重启应用或重编插件。

## 2. Host Freeze v1.1 回声底座通用化（前端基座）
为让外部 `.plugin` 拥有与内置 `bugu`/`atproto` 对等的一等公民体验（母子光线、主题色雷达脉冲、聚焦态 `💬` 展开原评），前端基座做了零硬编码泛化：
- **母子光纤泛化**：[`cosmicRayEngine.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/cosmicRayEngine.ts) 放开 `bugu | atproto` 白名单，允许任意 `origin !== 'local' && origin !== 'manual'` 且带 `echoOf` 的卡片连线。
- **动态主题色光效**：[`promotionRegistry.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/promotionRegistry.ts) 新增 `hexToRgb`；[`CosmicRayNetwork.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/CosmicRayNetwork.svelte)、[`BuguRadarBeacon.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/modules/bugu/BuguRadarBeacon.svelte)、[`UICard.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/UICard.svelte) 与 [`App.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/App.svelte) 自动按模块 `ModuleManifest.ThemeColor` 渲染雷达波纹、渐变光晕与聚焦发光边框。
- **通用 `💬` 原评展开**：[`BabelCardBody.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/BabelCardBody.svelte) 支持 `card.meta.platformIcon` / `card.meta.platformLabel` 标头，并在 `card.meta.canFetchComments === true` 时显示 `💬`（及 `▲ likeCount`），点击统一路由至 `App.ExecuteModuleAction(card.origin, 'fetch_comments', { uri, parentCardId, meta })`。
- **临时态泛化**：[`gravityFallback.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/gravityFallback.ts)、[`stageCoords.ts`](file:///Users/kael/Projects/Finnegan/frontend/src/lib/stageCoords.ts) 与 [`CardCollectControl.svelte`](file:///Users/kael/Projects/Finnegan/frontend/src/components/cards/CardCollectControl.svelte) 将 `type === 'babel' | 'radar'` 及非 `local`/`manual` 的 `origin` 统一识别为临时回声卡（除非 `isTemporary === false`）。

## 3. 全局配置 Schema (`<home>/.finnegan/config.yml`)
宿主 [`config.go`](file:///Users/kael/Projects/Finnegan/core/config/config.go) 与 [`ReloadExternalPlugins`](file:///Users/kael/Projects/Finnegan/app_search_cmd.go) 自动把 `agora:` YAML 解码进 `req.Config`。[`plugins/agora/config.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/config.go) 通过指针中间结构体解析，确保显式 `false` / `0` 不被默认值覆盖（完整示例见 [`finnegan.example.yml`](file:///Users/kael/Projects/Finnegan/finnegan.example.yml) 第 9 节）：
- **顶层开关**：`enable_grounding`（默认 `true`）、`llm_id`（可选指定全局 `llms` 实例）、`model`、`translate_to_chinese`（默认 `true`）、`jina_api_key`、`v2ex_token`。
- **排序与过滤 (`ranking`)**：`sort_by`（`liveliness | comments | points | recency`）、`points_weight`（1.0）、`comments_weight`（2.0）、`recent_days`（365）、`min_comments`（5）、`max_threads`（6）、`comments_per_thread`（6）、`min_comment_runes`（20）。
- **多源列表 (`sources`)**：留空默认启用 `hn (quota=4)` + `v2ex (quota=2)`。支持各源独立配置 `enabled`、`quota`、`language (auto|zh|en)`、`timeout_s`、`token`、`options`；由 `selectBalancedFromSources` 按配额轮询 + URL 去重 + 剩余槽位回填。

## 4. 四类社区源引擎与协议

### 4.1 内置原生源 (`hn`, `v2ex`)
- `hn`（[`adapter_hn.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/adapter_hn.go)）：Algolia Search API (`num_comments>=min_comments`) + Algolia Items API 评论树。
- `v2ex`（[`adapter_v2ex.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/adapter_v2ex.go)）：Sov2ex（按 `ranking.recent_days` 截断 + 首词相关性校验）+ Grounding ID 回填 + V2EX v2/v1 回复接口。

### 4.2 通用零代码 URL 引擎 (`discourse`, `web`)
- `discourse`（[`adapter_discourse.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/adapter_discourse.go)）：只需配置 `url`（如 `https://linux.do`），自动请求 `<url>/search.json`（失败时走 Grounding `site:<host>/t/` 兜底）并抓取 `<url>/t/<id>.json` 结构化楼层、点赞权重与回帖直链。
- `web`（[`adapter_web.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/adapter_web.go)）：只需配置 `url`（如 `https://sspai.com`）。
  - **重要经验（Gemini Grounding Prompt）**：使用 `google_search` 工具时，必须使用**自然语言搜索提示词**（禁止强迫 `Output ONLY JSON`），否则 Gemini 会跳过检索返回空 `groundingChunks`；同时 `gemini-3*` 需显式传 `thinkingConfig.thinkingLevel: "low"`（`minimal` 在 `gemini-3.8-flash` 报 400），使 Grounding 检索耗时从 >35s 降至 ~10–14s（`web` 默认 `timeout_s=40`）。
  - **URL 鉴真与标题水合**：仅采用经 `resolveRedirectURL` 解析后的 `groundingChunks` 同域名真实路径；对返回裸域名（如 `sspai.com`）的 Chunk 并发抓取 HTML 前 64KB 提取 `<title>`/`<meta description>`。
  - **Jina 原评逐字摘录与防幻觉**：展开原评时抓取 `https://r.jina.ai/<url>`（保留前 6000 + 后 18000 runes 窗口以保护网页底部评论区），要求 LLM 仅逐字复制真实读者评论，并校验归一化文本锚点确实存在于抓回的网页文本中。

### 4.3 独立外部专用适配器协议 (`exec`, `http`)
[`adapter_external.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/adapter_external.go) 支持将反爬/需特定鉴权或跨语言的适配器放在 `agora.plugin` 之外：
- `type: exec`：通过 stdin/stdout 与本地脚本/可执行程序交互（`command` 支持 `~/`、`\$ENV` 与相对 `\$FINNEGAN_HOME`）。
- `type: http`：向 `endpoint` 发送 `POST application/json`（可选 `Authorization: Bearer <token>`）。
- **2-动词 JSON 契约**：
  - 搜索请求：`{"action":"search","source_id":"...","topic":"...","en_queries":[...],"zh_queries":[...],"limit":4,"ranking":{...},"options":{...}}` -> 响应 `{"threads":[{thread_id,title,original_text,url,author_name,published_at,points,comment_count}]}`。
  - 评论请求：`{"action":"comments","source_id":"...","thread_id":"...","url":"...","limit":6,"min_comment_runes":20,"ranking":{...},"options":{...}}` -> 响应 `{"comments":[{comment_id,original_text,url,author_name,published_at,score}]}`。

### 4.4 Gemini HTTP 429 自动故障转移
[`grounding.go`](file:///Users/kael/Projects/Finnegan/plugins/agora/grounding.go) 在未固定 `llm_id` 时按 `distiller -> default -> 其他按名排序的 Gemini 条目 -> GEMINI_API_KEY` 构建去重候选列表；遇 HTTP `429 RESOURCE_EXHAUSTED` 自动切换下一备用 Key。

## 5. 编译与热更新
```bash
CGO_ENABLED=0 go build -o ~/Documents/Finnegan/.finnegan/plugins/agora.plugin ./plugins/agora
```
更新二进制后，或在修改全局 `<home>/.finnegan/config.yml` 中的 `agora:` 配置后，在 OmniBar 执行 `/reload` 即可生效。
