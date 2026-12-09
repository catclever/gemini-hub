---
id: v2_providers_specialized_010
title: 实现 v2.0 四大固定网站特化 Provider 与真随机采样引擎
status: in_review
priority: high
tags:
- v2.0
- providers
- random-stream
session: conversation://8f743434-4a3d-4538-99cc-84510802c6b6
---

# 实现 v2.0 四大固定网站特化 Provider 与真随机采样引擎

## 任务目标与背景
升级并新增 4 大固定网站频道特化 Provider 引擎（零外部依赖）：
1. WallhavenProvider (src/providers/wallhaven.js)：统一追加 ?apikey= 查询参数规避 CORS OPTIONS 预检失败，支持动态 6 位随机 seed 生成、收藏夹 username 路径拼接 (/collections/{username}/{id})、testConnection() 连通性与鉴权诊断，以及多检索词与多收藏夹混合随机采样。
2. PhotographyProvider (src/providers/unsplash_pexels.js)：支持 Pexels / Unsplash API Key 鉴权检索，并提供免 Key 开箱即用的精选高清摄影随机流降级（Wikimedia Commons Featured Pictures / 公开摄影源），支持多主题词与画幅比例过滤。
3. BooruProvider (src/providers/booru.js)：免 Key 直连二次元高清插画站，支持 Safebooru（全年龄）与 Konachan 模式切换、多 Tag 抽样及深层随机页空结果自动回退第1页兜底。
4. BingProvider (src/providers/bing.js)：支持多国家/地区市场子主题（zh-CN/ja-JP/en-US/en-GB/de-DE 等）并行拉取、按 OHR 基础 ID 跨市场去重与洗牌。
所有 Provider 输出统一 V2 FeedItem 结构（uid, id, channelId, channelName, url, previewUrl, width, height, resolution, aspectRatio, tags, sourceUrl, title），并配套完整 node:test 单元测试。
参考知识文档：kb/eagle_v1_1.md, kb/eagle_dist_eagleplugin.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论 (待用户实机体验确认)
- **质量与功能验证**：`npm test` 集成运行通过（`WallhavenProvider` / `PhotographyProvider` / `BooruProvider` / `BingProvider` 四大引擎共 18 suites / 44 unit tests 100% PASS，全仓总计 32 suites / 93 pass / 0 fail，耗时 161.95ms）。已验证 `?apikey=` 无预检鉴权、6 位动态随机 Seed、个人收藏夹 `username` 路径校验、Wikimedia 免密摄影流降级、Safebooru 深页空响应回退重试与 Bing OHR 跨国同图去重。
- **交付与产物路径**：已合入 `eagle_feed_channel/src/providers/{wallhaven,unsplash_pexels,booru,bing}.js` 并打入 `eagle_feed_channel/dist/eagle_feed_channel.eagleplugin`。
