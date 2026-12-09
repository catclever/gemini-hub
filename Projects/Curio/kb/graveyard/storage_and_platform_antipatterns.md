---
title: Curio 架构与平台反模式红线
description: Curio 落地前识别并规避的 5 类核心反模式：Caches 放未同步数据、ImageIO 不支持 WebP 编码、FUSE/302 403、上传与
  VLM 强耦合、阿里系仅抓 fetch/XHR 漏 JSONP。
date: '2026-12-02'
---

# Curio 架构与平台反模式红线

以下设计陷阱在架构评审阶段已显式规避，后续实现或重构严禁重新引入：

## 1. 禁止将 SQLite 或未同步 `staging/` 放入 `~/Library/Caches/`
- **风险**：macOS 磁盘压力或清理工具会随时清空 `Caches/`，导致离线收藏原图与 `sync_queue` 永久丢失。
- **正确做法**：`curio.sqlite` 与 `staging/` 必须存于 `~/Library/Application Support/dev.local.curio/`，仅将可重建的 `thumbs/` 与 `lru_originals/` 放在 `Caches/`。

## 2. 禁止依赖 macOS 原生 `ImageIO` 编码 WebP 缩略图
- **风险**：Apple `CGImageDestination` 在 macOS 上支持 WebP 解码，但**不支持原生 WebP 编码**；若硬写 `public.webp` 会运行时编码失败，引入 `libwebp` 又增加不必要的 C 依赖且降低部分场景直览兼容性。
- **正确做法**：默认使用 macOS 原生 `ImageIO` 输出 JPEG (`thumb.jpg`, 400px, quality 0.78)。

## 3. 禁止使用 FUSE / rclone 挂载 115 网盘或 Alist 302 重定向模式
- **风险**：macOS FUSE/rclone 挂载易导致 Finder 假死、掉线及云端 SQLite 锁库损坏；Alist 115 驱动若设为 302 重定向，直链校验特定 User-Agent 会导致 `URLSession` 拉图返回 `403`。
- **正确做法**：原生 `URLSession` 直连 Alist `/dav` + 要求 Alist 开启 `Native Proxy` / 代理 URL + `sync_queue` 串行并发 `1` + `600ms` 节流。

## 4. 禁止将原图上传队列强耦合在 VLM 清洗完成之后
- **风险**：Phase 1 未接入 AI、用户关闭 `autoProcessOnSave` 或 VLM 接口超时/报错时，会导致原图永远滞留本地 `staging/` 无法归档到 115。
- **正确做法**：收藏即入队 `item_bundle` 上传原图与初始 `meta.json`，VLM 完成后再追加轻量 `item_meta` 覆盖同步。

## 5. 禁止仅拦截 `fetch`/`XHR` 而忽略阿里系 JSONP 与首屏注水状态
- **风险**：淘宝 / 1688 部分 `mtop` 详情与评价接口通过 `<script>` JSONP 或首屏内联 `__INIT_DATA` 下发，仅 hook `fetch`/`XHR` 会漏采关键商品与评论数据。
- **正确做法**：`WKUserScript` 需同时覆盖 `fetch`、`XHR`、`mtop` JSONP 回调及首屏全局注水对象。
