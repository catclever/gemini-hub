---
title: PhotoSync 架构、双库设计与运行环境拓扑
description: PhotoSync 三层架构实际目录布局、PG+SQLite 双库设计、独立 PVE + Mutagen 同步隔离规范及凭证安全配置。
date: '2026-11-24'
---

# PhotoSync 架构、双库设计与运行环境拓扑

## 1. 三层架构与目录布局（当前基线）
- **规则层 (`rules/`)**：Amber 声明式业务规则
  - `rules/ingest_rules.rb`：扫描入库、文件重命名、EXIF 提取、写 PG 并移入 `Ingested`
  - `rules/gallery_rules.rb`：调用 ImageMagick `convert` 生成 Immich 画廊代理图
  - `rules/upload_rules.rb`：多网盘分发（天翼 / 微云 `rclone`，115 分卷 ZIP + AList API 搬运）
  - `rules/sync_edits_rules.rb`：扫描修图副本与 XMP 元数据并覆盖更新代理图
- **核心领域层 (`src/`)**：
  - `src/models/core_schema.rb`：PostgreSQL 资产库 DDL 与 Sequel Models（Schema-First 只读）
  - `src/models/task_schema.rb`：SQLite 任务队列库 DDL 与 `SystemTaskModel`（已启用 `WAL` + `busy_timeout=5000`）
  - `src/entities.rb`：Dry::Struct 领域实体（由 `bin/tool_generate_entities.rb` 自动生成）
  - `src/config_loader.rb`：读取本地 `config.yml`，并支持环境变量覆盖（`PHOTO_SYNC_DATABASE_URL`, `ALIST_URL`, `ALIST_USER`, `ALIST_PASS`）
  - `src/adapters/`：外部副作用防腐蚀层（`file_system_adapter.rb`, `alist_helper.rb`, `rclone_adapter.rb`）
  - `src/repositories/asset_repository.rb`：资产三层表仓储
  - `src/utils/exif_parser.rb`：`exiftool` 元数据解析器
- **调度脚本层 (`bin/`)**：
  - `bin/daemon.rb`：双线程守护进程（Watcher 轮询目录 + Worker 消费 `system_tasks`）
  - `bin/cli.rb`：统一运维与手动任务提交 CLI
  - `bin/monitor.rb`：终端实时监控看板
  - `bin/workers/`：`worker_ingest.rb`, `worker_gallery.rb`, `worker_upload.rb`, `worker_sync_edits.rb`（后续新增 `worker_yike.rb`）
  - `bin/tool_*.rb`：相册重命名、状态重置、实体生成工具
- **独立 SDK 与 Web 面板 (`lib/`, `web/`)**：
  - `lib/yike_photo/`：一刻相册 SDK
  - `web/app.rb` & `web/views/`：Sinatra 控制台（`/` 监控面板、`/inbox` 修图收件箱、`/yike` 一刻选图推送）

## 2. 双库分离设计
1. **核心资产库（PostgreSQL）**：连接串配置在本地 `config.yml` 的 `database_url` 或 `ENV['PHOTO_SYNC_DATABASE_URL']`，维护 `media_assets`、`media_variants`、`media_locations` 三表。
2. **任务调度队列库（SQLite）**：位于 `data/tasks.sqlite3`（已被 `.gitignore` 忽略），维护 `system_tasks` 状态机表，开启 `WAL` 与 `busy_timeout=5000` 防止并发 I/O 锁冲突。

## 3. 部署拓扑与 Mutagen 同步隔离规范
- **源码仓库**：Mac 本地 `/Users/kael/workbench/photo_sync` ↔ GitHub 私有仓库 `catclever/photo_sync`。
- **运行实例**：独立 PVE Linux 实例（`/home/kael/photo_sync`），通过 Mutagen 同步代码。
- **Mutagen 必须忽略的路径**（否则会导致 Linux 原生 `vendor/` 扩展污染 Mac、运行中 SQLite 损坏报 `SQLite3::IOException`、日志文件稀疏膨胀）：
  - `data/`、`*.sqlite3*`、`*.log`、`vendor/`、`.bundle/`、`config.yml`、`cookie.txt`、`staged/`、`staging/`、`.git/`（若采用 GitHub 拉取则无需同步 `.git`）。

## 4. 敏感配置规范
- 提交仓库仅包含脱敏模板 `config.yml.example`。
- 实际 `config.yml`（含 `database_url` 与 `alist` 凭据）与 `cookie.txt`（一刻相册 Cookie）均在 `.gitignore` 中且按实例独立部署。
