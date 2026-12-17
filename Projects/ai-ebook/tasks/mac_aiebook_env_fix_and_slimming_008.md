---
id: mac_aiebook_env_fix_and_slimming_008
title: Mac 端底座收口：修复 .venv 分裂、移除内嵌 foliate-js 并补齐 PDF 扫描
status: backlog
priority: high
tags:
- mac
- swift
- python
- refactor
session: null
---

### 目标
对现有 `ai-ebook` Mac 端工程做瘦身与底座修复，为接入 Kavita WebKit 壳和 `rclone` 书库管理扫清历史遗留问题。

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- **统一 `.venv` Python 环境**：修复当前 `.venv/bin/python`（3.12 缺 `openai`）与 `python3.14`（缺 `bs4`/`lxml`）分裂问题，使用 `uv` 统一管理依赖并补齐 `pyproject.toml`，确保 `tools.py`、`core/metadata.py`、`core/search.py` 与 `core/ai_generator.py` 在同一解释器下均可正常运行。
- **移除内嵌 `foliate-js` 阅读器**：清理 `AiEbookApp/Sources/AiEbookApp/Reader/foliate-js` 嵌套仓库及相关本地阅读器死代码（保留可复用的金句卡片样式/资产参考，移除 `DescartesClient.swift` 等未用 stub 与未启用的 `SQLite.swift` 冗余依赖）。
- **补齐 PDF 管理支持**：在 `LibraryManager.swift` 中放开 `.pdf` 文件扫描，并在 `core/metadata.py` 中补充 PDF 标题/作者/封面提取（或安全兜底）。
- **Git 基线整理**：核对 `.gitignore` 并为 `/Users/kael/Projects/ai-ebook` 建立干净的初始 Git 提交。

### 验收标准
1. `.venv/bin/python` 可无报错导入 `bs4`, `lxml`, `pydantic`, `openai` 且 `tools.py --ipc-list`、`core/metadata.py`（测试 EPUB + PDF）实测通过。
2. `swift build` 在 `AiEbookApp/` 下零错误编译通过。
3. 书架挂载目录扫描可正确识别 `.epub`/`.mobi`/`.azw3`/`.pdf`。

### 排期调整记录
- 2026-12-17：公主指示本任务（移除 `foliate-js` 等 Mac 端瘦身收口）**放到最后执行**，等 PVE Kavita + Z-Library + WebKit 壳整套跑通验证稳定后再动手，避免提前破坏旧版阅读器。
