---
id: sync_capture_imageio_webdav_003
title: 'Task 2: 实现缩略图、Alist WebDAV 同步引擎与采集服务'
status: completed
priority: high
tags:
- phase1
- webdav
- sync
- capture
session: null
---

# Task 2: 实现缩略图、Alist WebDAV 同步引擎与采集服务

## 变更概述
- 实现 `ThumbnailGenerator`（原生 `ImageIO` 硬件加速 JPEG，默认宽 400px、质量 0.78，带透明通道白底合成及图像像素尺寸/扩展名辅助）。
- 实现 `LRUOriginalsCache`（管理 `Caches/dev.local.curio/lru_originals/` 500MB 上限，按 `staging -> lru -> Alist 按需拉取` 解析原图并 LRU 淘汰）。
- 实现 `AlistWebDAVClient`（原生 `URLSession` HTTP Basic Auth、内存 `createdDirCache` 递归 `MKCOL`、`PUT`、`GET`、`HEAD Content-Length` 校验、`PROPFIND` XML 解析、`requestIntervalMs` 间隔节流、`testConnection()` 与未配置安全判定）。
- 实现 `SyncQueueActor`（并发=1 串行出站调度、`429/503` 按 `5s->15s->60s->300s` 指数退避、写后校验通过且 `deleteLocalAfterSync=true` 时淘汰 `staging/<uuid>/` 同时保留 `thumbs/<uuid>.jpg`、未配置 Alist 时挂起在 `.unconfigured` 状态、`AsyncStream` 状态推送）。
- 实现 `CaptureServiceActor`（与 AI VLM 严格解耦：Safari UA + Referer 拉图过滤 `<300px` 详情图、写缩略图与 `meta.json` v1、自动建档新店、事务落库并立即入队 `item_bundle` / `shop_meta`，另提供 `updateCuratorNote` / `updateItemStatus`）。
- 编写 `SyncCaptureTests.swift`（`MockURLProtocol` + `CurioPaths.temporary` + `InMemorySecretStore`）。

## 验证结论
- **质量与功能验证**：
  - 沙盒内执行完整 `swift test`（含 `--disable-sandbox` 与本地缓存隔离路径）。
  - 编译：`Build complete! (4.34秒)`，退出码 `0`，零错误零警告。
  - 全量单测：`Test run with 30 tests in 3 suites passed after 0.170 seconds.`（`SyncCaptureTests` 13/13、`FoundationTests` 9/9、`BrowserExtractorTests` 8/8 全部通过）。
- **交付与环境流向**：
  - 新增文件：`Sources/CurioCore/Media/{ThumbnailGenerator,LRUOriginalsCache}.swift`、`Sources/CurioCore/Sync/{AlistWebDAVClient,SyncQueueActor}.swift`、`Sources/CurioCore/Capture/CaptureServiceActor.swift`、`Tests/CurioCoreTests/SyncCaptureTests.swift`。
