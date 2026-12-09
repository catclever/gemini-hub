---
id: weekly_cache_cleanup_launchagent_003
title: 执行首次缓存清理并配置每周自动清理 LaunchAgent
status: completed
priority: medium
tags:
- scripts
- launchd
- storage
session: conversation://6ac2283b-861d-43be-acaf-3973883cb557
---

# 执行首次缓存清理并配置每周自动清理 LaunchAgent

## 变更概述
执行 /Users/kael/Library/Scripts/clean_caches.sh 首次纯缓存清理，并创建与加载每周日凌晨 03:30 自动执行的 LaunchAgent (/Users/kael/Library/LaunchAgents/com.kael.clean-caches.plist，日志写入 /Users/kael/Library/Logs/clean_caches.log)。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量验证**：
   - 执行 `/bin/bash /Users/kael/Library/Scripts/clean_caches.sh` 退出码 `0`，实测释放 **`10.2 GiB`**（CLI 剪枝 `2.5 GiB`：含 `npm 1.8 GiB`、`Go build cache 695.2 MiB`、`pip 4.3 MiB`；目录与过期日志 `7.7 GiB`：含 `W&B 1.3 GiB`、`WorkBuddy backups 956.6 MiB`、`GoogleUpdater 778.5 MiB`、`TRAE SOLO 754.7 MiB`、`Bitwarden 643.5 MiB`、`npm _npx 515.9 MiB`、`CrossOver installers 474.2 MiB`、`Jedi 457.7 MiB`、`DuckDuckGo Sparkle 384.6 MiB`、`node-gyp 376.3 MiB`、`Heroic 331.3 MiB`、`Ferdium remnant 305.6 MiB`、`Legacy pip 198.5 MiB`、`DriveFS logs 183.1 MiB`、`Cycles kernels 110.0 MiB` 等；`uv cache prune` 报告 `0 B`，因 `5.3 GiB` 均通过 APFS 硬链接/引用活跃绑定于现有 `.venv`）。
   - 执行 `df -h /` 退出码 `0`，可用空间由清理前的 `59Gi` 升至 **`68Gi`**（Capacity `16%`）。
   - 执行 `plutil -lint /Users/kael/Library/LaunchAgents/com.kael.clean-caches.plist && launchctl bootstrap gui/501 /Users/kael/Library/LaunchAgents/com.kael.clean-caches.plist && launchctl print gui/501/com.kael.clean-caches` 退出码 `0`，返回 `OK` 并成功挂载至 `gui/501` 域。
2. **交付状态**：
   - 脚本与定时器已全部配置落盘：`/Users/kael/Library/Scripts/clean_caches.sh`、`/Users/kael/Library/LaunchAgents/com.kael.clean-caches.plist`（每周日 03:30 触发，休眠后唤醒补跑，日志输出至 `/Users/kael/Library/Logs/clean_caches.log`）。
