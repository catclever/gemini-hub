---
id: v21_core_dynamic_hidden_channels_018
title: 重构 v2.1 动态多频道状态机、独立收藏频道与隐藏流严格隔离引擎
status: in_review
priority: high
tags:
- v2.1
- core
- dynamic-channels
- hidden-isolation
session: conversation://8f743434-4a3d-4538-99cc-84510802c6b6
---

# 重构 v2.1 动态多频道状态机、独立收藏频道与隐藏流严格隔离引擎

## 任务目标与背景
升级 v2.1 核心状态机与跨站流混合器：1) `channel_manager.js` 升级为「4 大图站凭证底座 (`sites`) + 动态独立多频道 (`channels`) + `v2->v3` 无缝迁移」模型，支持 `addChannel`/`updateChannel`/`removeChannel`/`promoteWallhavenCollection`/`setChannelHidden` 及 `columnCount: 3`、`imageQualityMode: 'hd'`、`hiddenShortcut` 偏好；2) `feed_mixer.js` 按 `ch.siteId` 路由适配器，严格隔离 `hidden === true` 频道（`all` 混合流绝不混抽隐藏频道，仅在显式指定 `channelFilter === hiddenId` 时单独加载）。参考知识库：`kb/eagle_v2_infinite_gallery.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Quality & Delivery Trace）
- **合并文件**：[channel_manager.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/core/channel_manager.js)、[feed_mixer.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/core/feed_mixer.js)、[channel_manager.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/channel_manager.test.js)、[feed_mixer.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/feed_mixer.test.js)（原文件已保留 `.bak` 备份）。
- **验证命令**：`node eagle_feed_channel/scripts/pack.js && node --test eagle_feed_channel/tests/*.test.js` -> **35 suites / 111 tests / 111 pass / 0 fail**（`144.79ms`），涵盖 `v2 -> v3` 存档迁移、`promoteWallhavenCollection`、`hidden` 严格流隔离及按 `siteId` 动态路由验证。
