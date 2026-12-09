---
title: Curio 系统架构与 Alist WebDAV 冷热分离规范
description: Curio 核心技术栈、Design Tokens、三层冷热分离存储架构（115 Alist WebDAV / Application Support
  / Caches）、串行同步队列与上传/VLM 解耦流水线规范。
date: '2026-12-02'
---

# Curio 系统架构与 Alist WebDAV 冷热分离规范

## 1. 产品定位与基础栈
- **目标平台**：macOS 14.0+ (Sonoma / Sequoia)
- **语言与框架**：Swift 6 + AppKit (`NSWindow` / `WKWebView`) + SwiftUI（画廊 / 店铺街 / 对比矩阵）
- **本地索引**：SQLite（`GRDB.swift`，启用 `WAL` + `foreign_keys = ON`）
- **云端同步**：原生 `URLSession` 直连 Alist WebDAV (`/dav`)，禁止使用 FUSE / rclone 本地挂载
- **Bundle ID**：`dev.local.curio`（非 App Sandbox 本地直装 / Developer ID 分发，支持直接读写 `~/.config/curio/config.json`）

## 2. 视觉 Design Tokens
| 语义角色 | 名称 | 色值 / 材质 | 适用场景 |
| :--- | :--- | :--- | :--- |
| Primary Accent | Muted Terracotta（赤陶灰褐） | `#C87D65` | 收藏微光 Toast、当前选中看板、核心 CTA |
| Trust / Shop | Sage Mist（雾鼠尾草） | `#7E9A8B` | 认证宝藏店铺徽章、「已解毒」理性省钱统计 |
| Warning / Minefield | Muted Rust（铁锈红） | `#B85C5C` | 差评排雷高亮、公模换壳预警、价格上涨提示 |
| Window Surface | Smoked Plum Glass（烟熏雾底） | `#1C191D` @ 82% + `.hudWindow` | 侧栏、顶部极简导航条、画廊底板 |

## 3. 三层冷热分离存储架构

| 层级 | 路径 | 内容 | 职责与可靠性 |
| :--- | :--- | :--- | :--- |
| **云端真相源 (Cold Vault)** | 115 网盘 `CurioVault/`（经 Alist `/dav`） | `vault_version.json`、`boards.json`、`shops/<shop_id>.json`、`items/YYYY-MM/<uuid>/{meta.json, thumb.jpg, originals/*}` | 纯文本 JSON + 不可变小文件，规避 115 不支持随机写与云端 SQLite 锁库；按年月分桶防目录列表限流 |
| **本地持久状态 (Persistent State)** | `~/Library/Application Support/dev.local.curio/` | `curio.sqlite`（含 `sync_queue`）、`staging/`（待上传暂存原图与 `meta.json`） | 受保护持久化目录，避免 macOS 清理 `Caches/` 造成离线收藏原图与队列丢失 |
| **本地热缓存 (Hot Cache)** | `~/Library/Caches/dev.local.curio/` | `thumbs/<uuid>.jpg`（原生 `ImageIO` JPEG，400px，质量 0.78，~25–35KB）、`lru_originals/`（默认上限 500MB） | 可随时清空并从云端无损冷重建；画廊浏览/筛选 100% 本地 0 网络 |

## 4. Alist WebDAV 同步与解耦流水线
1. **Alist 侧配置前提**：115 驱动 WebDAV 策略必须设为 `Native Proxy`（本机代理）或 `使用代理 URL`，防止 302 重定向到 115 直链因 UA 校验返回 `403`。
2. **串行限速队列 (`sync_queue`)**：
   - `maxConcurrency = 1`，请求冷却间隔 `600ms`；遇 `429/503` 执行指数退避 `5s -> 15s -> 60s -> 300s`。
   - 内存维护 `createdDirCache`，上传前按层级补发 `MKCOL`（`201` / `405` 均视为成功）。
   - 写后校验 `201/204`（及可选 `HEAD Content-Length` 一致）后，删除本地 `Application Support/.../staging/<uuid>/originals/`，保留 `Caches/.../thumbs/<uuid>.jpg`。
3. **收藏与 AI 管线解耦**：
   - `⌘S` 盲收落盘后立即将 `item_bundle`（初始 `meta.json` + `thumb.jpg` + `originals/`）及新店 `shop_meta` 推入 `sync_queue`，不等待 VLM。
   - Phase 2+ 开启 `autoProcessOnSave` 时，Swift `Actor` 异步调用 VLM 清洗标题、提取 `specs` / `tags` / `boardIds` / `reviewRisks`，完成后更新 SQLite 并追加轻量 `item_meta` 覆盖同步。
4. **冷重建与可变文件合并**：
   - 新机/清缓存执行 `Rebuild Index`：低并发 `PROPFIND (Depth: 1)` 仅拉取 `boards.json`、`shops/*.json` 与单品 `meta.json` + `thumb.jpg`（跳过 `originals/`）。
   - MVP 为单主力机写入，可变文件按 `updatedAt` 采用 LWW；解毒账本统计口径优先取 `latest_verified_price ?? latest_price`。
