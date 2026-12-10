---
id: v211_channel_3h_cache_020
title: 实现频道 3 小时短期缓存机制（普通持久化 / 隐藏频道仅内存）
status: in_review
priority: high
tags:
- v2.1.1
- cache
- 3h-ttl
- privacy
session: conversation://8f743434-4a3d-4538-99cc-84510802c6b6
---

# 实现频道 3 小时短期缓存机制（普通持久化 / 隐藏频道仅内存）

## 任务目标与背景
为频道实现 3 小时短期缓存机制：1) 新增 `src/core/feed_cache.js`（默认 3h TTL = 10800000ms，按筛选视角 `all` / `channelId` 缓存列表快照、`seenUids`、`cursors`、`scrollTop`、`signature` 与时间戳；普通频道持久化到 `localStorage` 且带每频道上限与 LRU 配额保护；隐藏频道强制仅存内存、关窗即清零痕）；2) `feed_mixer.js` 补齐 `exportState()` 与 `restoreState()` 以便无损续滑；3) UI 工具栏新增 `#feed-cache-badge` 展示缓存剩余时间，`🔄 重新随机` 或配置变更立即失效重抽。参考知识库：`kb/eagle_v2_infinite_gallery.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Quality & Delivery Trace）
- **核心与前端合并文件**：[feed_cache.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/core/feed_cache.js)、[feed_mixer.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/core/feed_mixer.js)、[ui_helpers.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/ui/ui_helpers.js)、[index.html](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/ui/index.html)、[styles.css](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/ui/styles.css)、[app.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/ui/app.js)、[feed_cache.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/feed_cache.test.js)、[feed_mixer.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/feed_mixer.test.js)、[ui_helpers.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/ui_helpers.test.js)。
- **实测打包与全量单测**：执行 `node eagle_feed_channel/scripts/pack.js && node --test eagle_feed_channel/tests/*.test.js`：
  - 产出正式包：[eagle_feed_channel.eagleplugin](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/dist/eagle_feed_channel.eagleplugin)（`14` 个白名单文件，`99,495 bytes`）。
  - 测试汇总：**37 suites / 123 tests / 123 pass / 0 fail**（`194.08ms`），包含 3h TTL、签名失效、隐藏频道纯内存零持久化、LRU 配额保护、`FeedMixer` 断点续滑与 `#feed-cache-badge` UI 契约验证。
