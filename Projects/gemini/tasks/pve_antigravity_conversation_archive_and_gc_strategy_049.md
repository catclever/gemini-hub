---
id: pve_antigravity_conversation_archive_and_gc_strategy_049
title: 调研并设计 PVE .gemini/antigravity 与 antigravity-cli 历史会话归档及清理机制
status: backlog
priority: medium
tags:
- pve
- antigravity
- archive
- gc
session: null
---

# 调研并设计 PVE .gemini/antigravity 与 antigravity-cli 历史会话归档及清理机制

## 任务目标与背景
PVE (`/root/.gemini/antigravity` 1.6G: conversations 1.2G, brain 343M, conversation_summaries.db.corrupted_bak 13M; `/root/.gemini/antigravity-cli` 794M: conversations 418M, brain 306M) 目前缺少自动归档与定期 GC 机制。对比 Mac 现状：Mac 上仅存在两套脚本——1) `~/.gemini/config/scripts/clean_subagents.py`（仅在主代理节点 A/B 或 `/subagent-gc` 时清理过期孤儿子代理及 ghost SQLite 行，刻意保护 `protectedMain` 主对话）；2) `/Users/kael/Library/Scripts/clean_antigravity.py`（仅清理 IDE `workspaceStorage` / `CachedData` / `Cache` / `Code Cache`，不触碰 `~/.gemini/antigravity/conversations` 与 `brain`）。需进一步调研并设计 PVE 侧主对话历史与脑区目录的归档/压缩/分级保留策略：1) 定期对 PVE IDE+CLI 双根目录运行 `clean_subagents.py --all-sessions`；2) 超期主对话（conversations/*.pb + brain/<uuid> + SQLite 索引）的冷归档/压缩或按天数淘汰方案；3) 清理 `.corrupted_bak` 等损坏备份时的安全校验边界。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
