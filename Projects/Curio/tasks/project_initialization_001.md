---
id: project_initialization_001
title: 初始化 Curio 项目元数据、知识库与 Git 仓库
status: completed
priority: high
tags:
- init
- architecture
- docs
session: conversation://01ac71a0-1a29-45c6-be43-0e7725eea3e4
---

# 初始化 Curio 项目元数据、知识库与 Git 仓库

## 变更概述
- 解析并创建集中元数据目录 `~/.gemini/Projects/Curio/`（含 `docs/`、`kb/graveyard/`、`tasks/`、`design/{brainstorms,tentative,deprecated}/`、`commands/`），完成目录根授权检查。
- 修订工作区 `idea.md` 中 5 项设计细节：持久化与热缓存路径拆分（`Application Support` vs `Caches`）、非 App Sandbox 权限前提、原生 `ImageIO` JPEG 缩略图、上传队列与 VLM 异步管线解耦、阿里系 JSONP/首屏注水与 `WKUIDelegate` 补齐、`shops.id` 统一及三处 JSON URL 清洗。
- 编写按角色分段的 `IRON_RULES.md`（`Project-Environment: Local`）与 `git_status.md`，通过 `knowledge-manager` MCP 沉淀 2 篇活跃架构/协议知识卡与 1 篇反模式红线卡。
- 配置 macOS/Swift/Curio `.gitignore` 并初始化本地 Git 仓库（`main` 分支）。

## 验证结论
- **质量与功能验证**：
  - `grep -nE "webp|WebP|_shop_|\]\(http" idea.md` 确认零 WebP/Markdown URL/`1688_shop_` 命名残留（仅余合规字段名 `platform_shop_id` 与索引 `idx_items_shop_id`）。
  - `python3` 解析校验 `idea.md` 内全部 JSON 示例块：`Validated 2 JSON blocks OK`（exit 0）。
  - `kb_search(project="Curio", scope="all")` 确认 `kb/knowledge.md`（2 篇活跃卡）与 `kb/graveyard/grave.md`（1 篇反模式卡）索引全部同步；`git status --short` 返回空输出（工作树干净）。
- **交付与环境流向**：
  - 本地仓库 `/Users/kael/Projects/Curio`（`main` 分支）：Commit `a006bcd`（`chore: initialize Curio workspace and finalize v1 specification`，3 files changed, 422 insertions）。
  - 集中元数据落盘：`~/.gemini/Projects/Curio/{IRON_RULES.md, git_status.md, kb/, tasks/project_initialization_001.md}`。
