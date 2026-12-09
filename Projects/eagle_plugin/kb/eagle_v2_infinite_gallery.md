---
title: Eagle 灵感电台 v2.0 无文件夹跨站无限瀑布流架构规范
description: 定义灵感电台 v2.0 固定四站点特化频道、跨站混合无限下滑瀑布流、Wallhaven ?apikey= 无预检鉴权与无文件夹直存 Eagle
  架构规范
date: '2026-11-12'
---

### Eagle 灵感电台 v2.0 架构规范（无文件夹 · 跨站混合无限瀑布流）

#### 1. 架构演进核心决策
- **无强制文件夹模型（Zero-Folder Direct Save）**：彻底移除 v1 自建 `📻 灵感电台` 目录树、`folderId` 映射、关停即焚与独立密码锁/1.5s 轮询。浏览阶段仅在插件 `1440×900` 宽屏画布内加载远程轻量预览图（零本地磁盘垃圾污染）；用户悬停点击 `📥 加入 Eagle` 或在高清灯箱按 `S` 键时，通过 `EagleBridge.saveWallpaperToEagle(item, { targetMode })` 双参调用 `eagle.item.addFromURL(url, options)` 将无损高清原图、原生标签与来源链接静默导入 Eagle 当前选中目录（未选中则归入「未分类」）。
- **固定内置 4 大网站频道（1 站 = 1 专属配置页）**：移除任意频道增删，内置 `wallhaven`、`photography`（Unsplash / Pexels + Wikimedia Commons 免 Key 精选降级）、`anime_booru`（Safebooru / Konachan 免 Key 直连）、`bing`（多国市场 `mkt` 独立开关 + OHR 跨国同图去重）。

#### 2. 关键技术避坑与随机性保障
- **Wallhaven CORS 预检与收藏夹规范**：
  1. 鉴权统一通过 URL 查询参数 `?apikey=...` 注入，避免在浏览器/Electron 跨域 `fetch` 中携带自定义 `X-API-Key` 请求头触发 `OPTIONS` 预检被反代拦截；
  2. 拉取个人收藏夹内部壁纸接口 `/collections/{username}/{id}` 强制要求 `username`，已在配置面板提供 `Username` 字段与未填提醒；
  3. 真随机采样：每次重置或启动动态生成 6 位 `[a-zA-Z0-9]{6}` `seed` 并递增翻页，无检索词时不强制附加 `q=wallpaper`，从而覆盖全站完整图库。
- **零抖动无限下滑瀑布流（Shortest-Column Masonry）**：
  - 使用 `columnCount`（2~6 列实时缩放）垂直 Flex 列配合最短虚拟高度列分配算法（`pickShortestColumnIndex`）与卡片预设 `aspect-ratio`，保证 `IntersectionObserver` 触底续载新批次时上方已渲染卡片 100% 零重排跳动。
- **响应式重随机制**：`ChannelManager.computeStreamSignature()` 监听频道启停、凭证、过滤项、检索词胶囊及收藏夹子项的【启用 / 临时停用】变更，一旦签名变化立即触发 `FeedMixer.reset()`（递增 `generation` 丢弃过时在途请求，清空 `seenUids` 并重新随机洗牌）。
