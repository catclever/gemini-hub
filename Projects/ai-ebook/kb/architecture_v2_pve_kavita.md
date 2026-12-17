---
title: ai-ebook v2 总体架构与 PVE 基础设施拓扑
description: ai-ebook v2 架构蓝图：PVE (LXC 107 Dockge + Kavita + Z-Library 同步) 与 Mac (AiEbookApp
  WebKit 增强壳 + rclone 管理) 分工及拓扑约束
date: '2026-12-17'
---

# ai-ebook v2 总体架构与 PVE 基础设施拓扑

## 1. 职责分工
- **PVE 服务器 (`172.16.51.100`) — 书库存储、自动拉书与多端阅读中枢**：
  - 统一电子书目录：`/mnt/pve/hdd-storage/CyberData/books`（机械盘总计 916G，余量 467G）。
  - **LXC `107 DepotShip` (`172.16.51.7`)**：Dockge 宿主机（`:5001`，栈目录 `/opt/stacks`），挂载 `/mnt/pve/hdd-storage/CyberData/books -> /books`，承载：
    1. **Kavita**：多端阅读引擎、进度同步、EPUB 标注持久化、阅读统计、OPDS / KOReader 同步接口。
    2. **Z-Library 自动同步服务**：按账号书单/收藏/下载记录自动去重限速拉取电子书落盘 `/books`（需要代理时走同网段 `106 mihomo` `172.16.51.6`）。
  - **LXC `103 alist-bridge` (`172.16.51.13`, Alist `:5244`)**：已挂载 `CyberData -> /mnt/CyberData`，负责 `rclone` 与 WebDAV 访问（文石原生 NeoReader 与 Mac `rclone` 可直接复用，**CyberData 不走 Samba**）。
- **Mac 端 (`AiEbookApp`) — 书库管理、EPUB 加工与 Kavita WebKit 增强壳**：
  - **管理侧**：通过本地 `rclone` 映射/同步目录接入 `LibraryManager.mountPoints`，负责书架整理、PDF/EPUB/MOBI/AZW3 识别、EPUB 流水线处理（含 Boox 注解偏移修复）与 AI 脚本生成。
  - **阅读增强侧**：移除沉重的内嵌 `foliate-js`，改用 `WKWebView` 封装 PVE Kavita Web 端，并通过松耦合的 `WKUserScript`（仅依赖标准 `window.getSelection()` / `location.href` + Kavita REST API，避免耦合 Kavita 内部 DOM）桥接 SwiftUI 原生外挂：
    - 金句卡片 PNG 生成（复用 `quote-image.js` 能力）
    - Finnegan 意识流直投（携带 Kavita Web Deep-link）
    - SwiftUI 原生 AI 伴读侧边栏（支持划词文字及扫描版 PDF 截屏多模态提问）
  - **离线兜底（待单独设计）**：不内置第二套阅读引擎，交由外部本地阅读器（Preview / Readest / Koodo Reader 等）原地打开，避免 Apple Books 复制入库污染。
- **文石 Boox 墨水屏**：
  - 偏好原生开机直读：通过 `103 alist-bridge` WebDAV 取书。
  - 偏好三端实时进度同步：使用 KOReader 接入 Kavita OPDS + Progress Sync API。

## 2. 已知历史问题与约束
- `.venv` 存在 Python 3.12（有 `bs4`/`lxml` 缺 `openai`）与 Python 3.14（有 `openai` 缺 `bs4`/`lxml`）分裂问题，需统一环境。
- `LibraryManager.swift` 原扫描逻辑排除了 `.pdf`，需补齐 `.pdf` 支持。
- LXC `107 DepotShip` 上运行着 `dockge`, `personal_pg_db`, `descartes-hub`, `colab-relay`, `any-listen` 等常驻服务，新增挂载点时需注意服务中断窗口并验证所有原有容器健康恢复。
