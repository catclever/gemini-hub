---
id: agora_community_plaza_plugin_205
title: 实现方案 A：Host 回声插件通用化与 agora 众声广场插件
status: completed
priority: high
tags:
- agora
- plugin
- host-freeze
- grounding
- hn
- v2ex
session: 17221484-dc8d-4852-840e-57ae129e31f2
---

# 实现方案 A：Host 回声插件通用化与 agora 众声广场插件

## 变更概述
按方案 A 实现 Host Freeze v1.1 回声底座通用化 + 外部单文件插件 plugins/agora/ (agora.plugin)：
1. 前端基座通用化（零硬编码 agora）：
   - cosmicRayEngine.ts: 母子光纤支持任意非 local/manual origin 外部回声卡片。
   - CosmicRayNetwork.svelte / BuguRadarBeacon.svelte / buguSession.ts / types.ts / App.svelte / UICard.svelte / promotionRegistry.ts: 动态读取模块 Manifest ThemeColor，统一用 hexToRgb 生成雷达波纹、渐变光晕、光子脉冲与聚焦边框。
   - BabelCardBody.svelte: 支持 card.meta.platformIcon / platformLabel 徽标及 card.meta.canFetchComments 通用展开评论按钮（调用 ExecuteModuleAction(card.origin, 'fetch_comments', ...)）。
   - gravityFallback.ts / stageCoords.ts / UICard.svelte / CardCollectControl.svelte: 通用化 isTemporaryCard / isTemporary 判断。
2. 外部插件 plugins/agora/ -> ~/Documents/Finnegan/.finnegan/plugins/agora.plugin：
   - 纯 Go 零三方依赖实现 --finnegan-manifest、/agora (agora:echo) 与 fetch_comments。
   - Gemini Search Grounding (google_search tool + x-goog-api-key header) 实现口语热词对齐 + EN/ZH 双语检索规划。
   - Hacker News (Algolia Search + Items API) 与 V2EX (Sov2ex 近一年过滤 + 主题/回复 JSON API) 并发只读抓取与 Stage 2 原评直出翻译。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证（前端测试/构建 + Go 单测/全量编译）**：
  - `npm --prefix /Users/kael/Projects/Finnegan/frontend test && npm --prefix /Users/kael/Projects/Finnegan/frontend run build`：89 suites / 309 tests 全部通过（0 fail），Vite 生产构建 114 modules 成功打包。
  - `GOCACHE=/Users/kael/Projects/Finnegan/.gocache go test -v ./plugins/agora/...`：5/5 单元测试通过（0.534s）。
  - `GOCACHE=/Users/kael/Projects/Finnegan/.gocache go build ./...`：退出码 0，全仓库 Go 编译无报错。
- **插件编译与实测验证（macOS 毛玻璃更新感受卡）**：
  - 已编译安装单文件二进制：`/Users/kael/Documents/Finnegan/.finnegan/plugins/agora.plugin`（`CGO_ENABLED=0`）。
  - **Stage 1（`agora:echo` + Gemini Search Grounding）**：成功对齐 `canonicalTopic: "macOS Liquid Glass"`，生成 `enQueries: ["macOS Liquid Glass", "macOS blur UI"]` 与 `zhQueries: ["macOS 液态玻璃", "macOS 毛玻璃"]`，均衡吐出 6 张高热讨论帖（HN 4 张 + V2EX 2 张，含 `Calyx` ▲28/💬35、V2EX `macOS 26 调查` 💬21、`Tell HN: Downgraded from Tahoe to Sequoia` 等），`meta.canFetchComments: true`。
  - **Stage 2（`fetch_comments` 展开 Thread #1）**：直接通过 HN Algolia Items API 吐出 6 条真实网友原评子卡（`echo_of` 指向热帖主卡，`matched_anchor: "热评原话"`），外文逐条直译为自然中文，零 AI 总结。
- **交付轨迹**：
  - 本地源码工作区 `/Users/kael/Projects/Finnegan` 与插件安装路径 `/Users/kael/Documents/Finnegan/.finnegan/plugins/agora.plugin` 均已就绪；已记录知识文档 `kb/agora_plugin.md`。
