---
id: atproto_bsky_liveliness_search_204
title: 优化 /bsky 检索策略：4D 窄焦 AND 查询、sort=top 与热度重排
status: completed
priority: medium
tags:
- atproto
- bsky
- search
- optimization
session: 17221484-dc8d-4852-840e-57ae129e31f2
---

# 优化 /bsky 检索策略：4D 窄焦 AND 查询、sort=top 与热度重排

## 变更概述
优化 modules/atproto (/bsky) 搜索相关度与社区热度：
1. modules/atproto/models/models.go: 为 Post 新增 PublishedAt 字段，贯通原帖与评论时间线透传。
2. modules/atproto/query_planner.go: 新增 4D 锚点结构化提取与窄焦查询生成器 BuildSearchQueries / BuildDeterministicQueries；支持自由词直搜、LLM 严格 JSON 双语短查询提炼（20s 超时）与无 mood 污染的确定性 AND 回退（彻底移除 '|' OR 拼接）。
3. modules/atproto/fetcher/fetcher.go: 新增 SearchQuery / SearchQueries / RankAndFilterPosts / IsColdLinkPromo / LivelinessScore；默认使用 sort=top（仅在唯一结果 <3 条时降级 sort=latest），按回复权重重排，过滤 0 互动外链推广噪音；透传帖子与评论的 CreatedAt。
4. modules/atproto/atproto.go: 接入结构化 4D 关键词与 BuildSearchQueries + SearchQueries，向 BlueskyGatekeeper 透传 Keywords 与 PublishedAt。
5. 补全 query_planner_test.go、fetcher_test.go 与 atproto_test.go 单元测试。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证（单元测试 & 编译）**：
  - `GOCACHE=/Users/kael/Projects/Finnegan/.gocache go test -v ./modules/atproto/...`：`Finnegan/modules/atproto` 10/10 PASS（0.574s），`Finnegan/modules/atproto/fetcher` 7/7 PASS（0.296s，随 `fetcher.go` 未再改动复用缓存），`Finnegan/modules/atproto/publisher` 3/3 PASS（0.297s）；总计 20/20 PASS。
  - `GOCACHE=/Users/kael/Projects/Finnegan/.gocache go build ./...`：退出码 0（全仓库 Go 编译无报错）。
- **实测联调验证（macOS 毛玻璃更新感受卡对比）**：
  - 改造前（旧 `|` OR 拼接、无 `sort=top`）：返回 5 条泛 `macOS` 软件推广/更新日志（全部 `likes=0 reposts=0 replies=0`）。
  - 改造后（真实运行 `AtProtoModule.ExecuteCommand("atproto:echo")`）：LLM 提炼窄焦查询 `[macOS "frosted glass", macOS transparency update, macOS 毛玻璃]`，`sort=top` 成功命中真实高互动吐槽帖：`@bell.bz`（`likes=61, replies=16`, `2026-01-15T10:55:01.142Z`）与 `@9to5mac.com`（`likes=21, replies=1`, `2026-05-10T14:16:37Z`）。
  - 附带观察到既有模块外小瑕疵：`core/llm/client.go` 全局设置 `ResponseMIMEType = "application/json"` 导致 `core/babel/translator.go` 纯文本翻译时偶尔返回 `{"translation": "..."}` JSON 包装；且逐条顺序翻译多条命中时在 45s 观察窗内尚未等到会话结束事件。
- **交付轨迹**：
  - 本地工作区 `/Users/kael/Projects/Finnegan`（通过 Mutagen 同步至 PVE `/root/Projects/Finnegan`）已完成修改与测试。
