---
id: organize_legacy_alchemy_golemry_goblins_017
title: 原地整编 2024-2025 alchemy/golemry/goblins 历史目录、排雷脱敏并归档入库
status: completed
priority: medium
tags:
- cleanup
- legacy
- security
- archive
session: conversation://bf21ef40-17c6-4dad-a689-79fef4f76a14
---

# 原地整编 2024-2025 alchemy/golemry/goblins 历史目录、排雷脱敏并归档入库

## 任务目标与背景
按方案 1 原地整编 2024-2025 历史脚本（alchemy/、golemry/、goblins/herbalist/），为每个目录建立 archive/ 归档旧版，脱敏 golemry/experimental station.ipynb 明文 HF_TOKEN，将 goblins/sen_info.ipynb 移入 gitignored vault/private_archive/，清理 build/egg-info/.ipynb_checkpoints/.ruby-lsp，大块跑图与抓取 JSON 移入 vault/legacy_outputs/，并补充各目录 README 后纳入 Git。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 安全、清理与回归验证 (Security, Hygiene & Regression Verification)
- **密钥扫描**：`grep -rnE "hf_[A-Za-z0-9]{10,}|sk-[A-Za-z0-9]{10,}|AIza[A-Za-z0-9_-]{20,}" alchemy golemry goblins`（Exit Code: `0`）——零真实密钥残留；仅未改动的 `goblins/forage/gleaner.py:1727` 命中目录名 `"hf_wikisource_cache"` 误报；`grep -n "hf_" golemry/sent_inference/experimental_station.ipynb` 返回 `0` 匹配。
- **PII 隔离校验**：`find goblins -iname "*sen_info*"` 为空；`vault/private_archive/sen_info.ipynb` 确认落盘于 gitignored 秘库，`goblins/.ipynb_checkpoints` 已清空。
- **构建/垃圾残留清理**：`goblins/伤寒文本提取`、`golemry/build`、`golemry/golemry_tool.egg-info`、`goblins/.ipynb_checkpoints`、`alchemy/.ruby-lsp`、`golemry/test_kv_storage`、`golemry/ag_kv/test_kv_storage` 均确认移除。
- **输出资产归库**：`vault/legacy_outputs/alchemy_token_analysis/`（6 个 `magnitude_analysis_20250723_*` 目录）与 `vault/legacy_outputs/goblins_herbalist/`（11 个 JSON 数据文件）均确认完整迁入。
- **现役全量单测**：`.venv/bin/pytest -q`（Exit Code: `0`）——**`117 passed, 1 skipped in 13.99s`**（`arcana/`、`astrolabe/`、`goblins/forage/` 零改动）。

### 2. 交付与环境流向 (Delivery & Environment Trace)
- **Git 提交**：`main` 分支提交 `5d14dbe`（`chore(legacy): organize 2024-2025 alchemy/golemry/goblins with per-dir archives and redact secrets`，87 files changed，`git status -s` 工作区完全干净）。
- **元数据同步**：同步更新 `~/.gemini/Projects/invoker/git_status.md`。
