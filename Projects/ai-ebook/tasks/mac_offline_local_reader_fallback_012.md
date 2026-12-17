---
id: mac_offline_local_reader_fallback_012
title: 【待细化设计】Mac 离线本地兜底阅读器调度（外部阅读器原地打开）
status: backlog
priority: low
tags:
- mac
- offline
- deferred-design
session: null
---

### 目标（待公主后续细化设计，暂不执行）
为 `AiEbookApp` 设计轻量的离线本地兜底阅读能力：在彻底断网无法连回 PVE Kavita 时，无需内置第二套阅读引擎，直接原地调用外部兼容性更好的本地阅读器打开 `rclone` 同步/缓存的电子书，避免 Apple Books 复制入库导致的文件重复与书库污染。

### 初步备选方向（后续细化）
- **通用调度**：通过 `NSWorkspace.shared.open` 按格式或用户偏好指定外部阅读器打开本地文件。
- **PDF 兜底**：优先调用 macOS 自带 Preview（预览），原地打开、零复制、支持原生批注。
- **全格式（EPUB / MOBI / AZW3 / PDF / CBZ）候选**：Readest、Koodo Reader、或 Calibre 独立 `ebook-viewer` 进程。
- **可配置化**：允许用户在 `AiEbookApp` 设置中按文件格式自定义默认外部阅读器（含系统默认 / Apple Books 选项）。

### 备注
公主明确指示“单独做一个任务，后续再细化设计”，本卡片保持 `backlog` 暂不派发执行。
