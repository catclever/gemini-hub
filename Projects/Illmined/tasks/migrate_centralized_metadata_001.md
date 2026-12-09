---
id: migrate_centralized_metadata_001
title: 初始化集中式项目元数据并迁移旧版 .agent 笔记
status: completed
priority: high
tags:
- metadata
- kb
- migration
session: conversation://32ec6645-61c5-4ee5-8761-e7c3a8cea5ec
---

# 初始化集中式项目元数据并迁移旧版 .agent 笔记

## 任务目标与背景
初始化 ~/.gemini/Projects/Illmined/ 集中式项目元数据（IRON_RULES.md、git_status.md、kb/ 核心架构与避坑公墓、design/ 归档），并清理工作区旧版 .agent/ 目录。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**：通过 `kb_search(project="Illmined", scope="all")` 校验知识库索引，确认 2 篇 Active 规范（`asymmetric_sparsity_architecture.md`、`playbook.md`）与 1 篇 Graveyard 反模式（`prefill_pruning_and_delta_sparsity.md`）已落盘；核验 `~/.gemini/Projects/Illmined/` 下 `IRON_RULES.md`、`git_status.md` 及 2 篇带日期 `design/` 文档创建成功，旧版 `.agent/` 目录已移除（退出码 0）。
- **交付与环境流向**：集中式元数据落盘于 `/Users/kael/.gemini/Projects/Illmined/`。
