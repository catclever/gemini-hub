---
id: v21_providers_hd_collections_017
title: 升级 v2.1 Wallhaven 独立收藏频道拉取与高清图源解析
status: in_review
priority: high
tags:
- v2.1
- providers
- wallhaven-collections
- hd-preview
session: conversation://8f743434-4a3d-4538-99cc-84510802c6b6
---

# 升级 v2.1 Wallhaven 独立收藏频道拉取与高清图源解析

## 任务目标与背景
升级 v2.1 站点 Provider 层：1) `wallhaven.js` 原生支持独立 `mode: 'collection'` 收藏频道（读取 `collectionIds`、`siteCredentials`/`credentials`、`meta.last_page` 全量随机分页），保留 `url: path` 原图直出与 `?apikey=` 无预检鉴权；2) `unsplash_pexels.js` 将 Pexels `previewUrl` 优先设为 `large2x` 并把 Wikimedia `iiurlwidth` 提升至 `1600`，解决横屏高分屏画质发虚问题。参考知识库：`kb/eagle_v2_infinite_gallery.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（Quality & Delivery Trace）
- **合并文件**：[wallhaven.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/providers/wallhaven.js)、[unsplash_pexels.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/src/providers/unsplash_pexels.js)、[wallhaven.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/wallhaven.test.js)、[unsplash_pexels.test.js](file:///Users/kael/Projects/eagle_plugin/eagle_feed_channel/tests/unsplash_pexels.test.js)（原文件已保留 `.bak` 备份）。
- **验证命令**：`node eagle_feed_channel/scripts/pack.js && node --test eagle_feed_channel/tests/*.test.js` -> **35 suites / 111 tests / 111 pass / 0 fail**（`144.79ms`），含 Wallhaven `mode === 'collection'` `meta.last_page` 全量分页及 Pexels `large2x` / Wikimedia `iiurlwidth=1600` 校验。
