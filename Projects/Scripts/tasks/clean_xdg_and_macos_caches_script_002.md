---
id: clean_xdg_and_macos_caches_script_002
title: 编写通用 XDG 与 macOS 纯缓存自动清理脚本 clean_caches.py
status: completed
priority: medium
tags:
- scripts
- storage
- xdg
session: conversation://6ac2283b-861d-43be-acaf-3973883cb557
---

# 编写通用 XDG 与 macOS 纯缓存自动清理脚本 clean_caches.py

## 变更概述
在 $SCRIPTS_PATH (/Users/kael/Library/Scripts/clean_caches.py) 新增纯 Python 3 零依赖的自动缓存清理脚本，覆盖 uv/npm/pip/Homebrew/Go 缓存剪枝，Google DriveFS 日志与 GoogleUpdater 缓存、各类应用更新器与迁移备份残留、XDG 与开发可再生缓存及可选浏览器/运行时缓存，支持 --dry-run、--days、--browsers、--runtimes、--all、--aggressive 与 --quiet 参数，并在无人值守环境下自动回落 XDG 路径。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量验证**：
   - 权限设置：`chmod +x /Users/kael/Library/Scripts/clean_caches.py` 退出码 `0`。
   - 最终修改后试运行验证：`python3 /Users/kael/Library/Scripts/clean_caches.py --dry-run` 退出码 `0`，实测识别目录目标 `7.7 GiB`（含 `Google DriveFS logs 183.1 MiB`、`GoogleUpdater crx_cache 778.5 MiB`、`Bitwarden updater cache 643.5 MiB`、`Ferdium updater remnant 305.6 MiB`、`Heroic updater cache 331.3 MiB`、`CrossOver installers 474.2 MiB`、`TRAE SOLO update zip 754.7 MiB`、`DuckDuckGo Sparkle cache 384.6 MiB`、`WorkBuddy migration backups 956.6 MiB`、`Legacy pip cache 198.5 MiB`、`npm _npx 526.0 MiB`、`node-gyp 376.3 MiB`、`Jedi 457.7 MiB`、`Cycles kernels 110.0 MiB`、`W&B logs 1.3 GiB` 等）及 CLI 缓存池 `8.1 GiB`（`uv 5.3 GiB`、`npm 1.8 GiB`、`pip 202.8 MiB`、`Go 818.4 MiB`），且未触发实际删除。
2. **交付状态**：
   - 脚本已落盘至 `/Users/kael/Library/Scripts/clean_caches.py` 并具备可执行权限（本地脚本目录，未配置远程 Git 推送）。

## 变更说明（升级为纯 Bash 版本）
- 按用户要求移除 Python 版本 `clean_caches.py`，并将原有 `/Users/kael/Library/Scripts/clean_caches.sh` 升级为 v5.0（纯 `bash` + macOS 原生 `find`/`du`/`stat`/`awk`，零外部运行时依赖）。
- 新增原子化目录项过期清理函数 `clean_entries_older`，用于 `npm _npx` 与 `WorkBuddy` 迁移备份，确保按包/备份整体清理。

## 最终验证结论
1. **质量验证**：
   - `rm -f /Users/kael/Library/Scripts/clean_caches.py && chmod +x /Users/kael/Library/Scripts/clean_caches.sh` 退出码 `0`。
   - `/bin/bash /Users/kael/Library/Scripts/clean_caches.sh --dry-run` 退出码 `0`，输出 `[SUMMARY] Dry-run only: directory targets = 7.7 GiB, CLI cache pools = 8.1 GiB (exact prune savings computed on run).`。
   - 联动清理验证：`rm -rf /Users/kael/Library/XDG/data/ai-models/ai-models /Users/kael/Library/XDG/data/julia/juliaup && julia -e 'using Pkg; Pkg.gc()'` 退出码 `0`；`ai-models` 降至 `121G`，`julia` 降至 `2.2G`（`Pkg.gc()` 报告 `Active artifact files: 20 found, Active scratchspaces: 1 found`，无过期包被删），系统卷可用空间 `df -h /` 为 `59Gi`。
2. **交付状态**：
   - 最终脚本路径：`/Users/kael/Library/Scripts/clean_caches.sh`（可执行，无 `.py` 残留）。
