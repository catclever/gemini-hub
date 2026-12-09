---
title: Eagle 云端保险箱 (eagle_cloud_vault v1.0) 架构与实现规范
description: 定义 Eagle 云端保险箱 (`eagle_cloud_vault` v1.0) 零依赖 WebDAV / Alist(115网盘) 增量备份、防风控熔断、历史快照、防误删孤儿清理、一键还原与
  .eagleplugin 打包架构规范
date: '2026-12-02'
---

# Eagle 云端保险箱 (`eagle_cloud_vault` v1.0) 架构与实现规范

## 1. 插件定位与交付产物
- **插件目录**：`eagle_cloud_vault/`（与 `eagle_feed_channel/` 平级，零外部 npm 依赖，纯 ES Modules + Node 22 / Electron 原生 API）。
- **Manifest 规范**：`id: "EAGLECLOUDVAULT"`、`logo: "logo.png"`（128×128 RGBA PNG 云盾图标）、`devTools: false`、`main.serviceMode: true`、`main.multiple: false`、`main.url: "src/ui/index.html"`。
- **正式安装包**：`eagle_cloud_vault/dist/eagle_cloud_vault.eagleplugin`（通过 `node eagle_cloud_vault/scripts/pack.js` 或 `npm run pack:vault` 幂等构建，白名单仅打包 `manifest.json`、`logo.png` 与 `src/**` 共 15 个生产文件）。

## 2. 面向 Alist / OpenList (115 网盘) 的核心架构设计
1. **零依赖存储协议抽象 (`src/providers/`)**：
   - `storage_provider.js` 定义统一 `StorageProvider` 抽象接口与结构化错误树（`AuthError`、`RateLimitError`、`RemoteNotFoundError`、`StorageError`）以及防穿越 `normalizeRelPath`。
   - `webdav_provider.js` 实现纯原生 WebDAV 客户端（Basic Auth、分路径段 UTF-8 编码、命名空间无关 Multi-Status XML 解析、`HEAD -> PROPFIND Depth: 0` 回退、探针读写删连通校验）。
   - **115/Alist `405` 精准区分**：`PUT` 返回 `405` 或响应体命中限流关键字（`访问上限`/`rate limit`/`too many`/`frequent`）立即抛出 `RateLimitError`；`MKCOL` 仅在无风控关键字时视为目录已存在。
2. **115 防风控限流与熔断器 (`src/core/rate_limiter.js`)**：
   - 内置 `alist_115_safe`（默认：并发 `1`、间隔 `800ms + 0~300ms` 抖动、指数退避、连续 3 次限流熔断冷却 `120s`）与 `nas_fast`（并发 `3`、间隔 `100ms`）预设，支持自定义覆盖与 `AbortSignal` 中断。
   - **单槽防死锁守卫**：当 `WebDavProvider` 已挂载 `RateLimiter` 时，上层 `BackupEngine` / `RestoreEngine` 自动避免二次包裹 `rateLimiter.schedule`，防止 `concurrency: 1` 自锁。
3. **零 `PROPFIND` 本地增量账本 (`src/core/state_store.js` & `library_scanner.js`)**：
   - 账本与配置通过原子写（`.tmp.<rand>` + `rename`）独立持久化在 `~/.eagle-cloud-vault/`（绝不污染 `.library` 本体），无 Node 环境时自动降级至 `localStorage`。
   - 增量扫描基于本地 `mtime.json` + 文件 `size/mtimeMs` 与 `ledger.files` 对比，**日常增量备份 0 次云端 `PROPFIND` 请求**，`knownDirs` 集合缓存跳过重复 `MKCOL`。
   - `skipThumbnails` 开关开启时仅跳过 `*_thumbnail.*` 上传，同时仍将物理存在文件记入 `localAllAssetRelPaths`，绝不误判为孤儿文件。
4. **断点续传、原子索引提交、防误删快照与一键还原 (`backup_engine.js` & `restore_engine.js`)**：
   - `pendingQueue` 每 5 个文件落盘一次，暂停/重启/触发 115 熔断后可从断点无缝续传。
   - **原子提交**：所有素材上传完成后才提交根目录 `metadata.json`/`mtime.json`/`tags.json`/`saved-filters.json`，并在 `_vault_snapshots/<YYYYMMDD-HHmmss>/` 写入轻量 `snapshot.json` 与索引副本。
   - **Append-Only 防误删**：`startBackup` 永不删除云端素材；删除本地文件后可通过 `scanOrphans()` 预览并经原生 HTML 模态窗确认后调用 `purgeOrphans()` 显式清理。
   - **一键还原**：支持从 `'latest'` 实时库或任意历史快照时间点拉回目标目录，自动跳过本地已存在且大小一致的文件实现断点续下。
5. **Eagle 运行时桥接与暗黑 UI (`eagle_bridge.js` & `src/ui/`)**：
   - 通过 `eagle.onPluginCreate` 实现 `serviceMode` 后台定时调度自动拉起，监听 `eagle.onLibraryChanged` 安全切换资源库，目录选择使用 `eagle.dialog.showOpenDialog`。
   - 严禁 `window.prompt/confirm/alert`，全输入框启用 `user-select: text`，包含概览与备份、快照与还原、孤儿清理、存储与防风控 4 个视图。

## 3. 自动化验证基线
- `node --test eagle_cloud_vault/tests/foundation.test.js`：4 suites, 21 passed, 0 failed
- `node --test eagle_cloud_vault/tests/engines.test.js`：2 suites, 10 passed, 0 failed
- `node --test eagle_cloud_vault/tests/ui_and_bridge.test.js`：3 suites, 17 passed, 0 failed（含 97/97 DOM ID 校验）
- `node eagle_cloud_vault/scripts/pack.js && node --test eagle_cloud_vault/tests/pack.test.js`：1 suite, 8 passed, 0 failed
- 合计：**10 suites, 56 passed, 0 failed**（零 Socket 绑定，全部纯内存 WebDAV Mock + 临时磁盘实测）。
