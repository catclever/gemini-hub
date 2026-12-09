---
id: upgrade_sync2gdrive_oneway_rclone_and_proxy_isolation_044
title: 重构 sync2gdrive 为单向 rclone 代理隔离模式并清理本机 DriveFS 物化缓存
status: completed
priority: high
tags:
- sync2gdrive
- rclone
- gdrive
- clash-verge
session: conversation://46611d22-d4b6-4d34-b83c-933193237ca5
---

# 重构 sync2gdrive 为单向 rclone 代理隔离模式并清理本机 DriveFS 物化缓存

## 变更概述
将本机 /Users/kael/Library/Scripts/sync2gdrive 重构为基于单向 rclone + Clash 7899 专口隔离（Plan A）的轻量传输工具，并新增 gdrive-pull 软链接与 /sync2gdrive 全局指令文档更新，同时清理本机 CloudStorage/hollyshit 与 .tmp 物化缓存。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与功能验证（Track 1）**：
  - 单元测试：`python3 /Users/kael/.gemini/antigravity/brain/46611d22-d4b6-4d34-b83c-933193237ca5/scratch/test_sync2gdrive.py` -> **Ran 6 tests in 1.262s — OK**（6/6 通过，覆盖 remote 优先级解析、CloudStorage 软链接/`..`/`.` 拦截、大模型后缀/体积护栏、限定子进程 `HTTPS_PROXY` 环境变量隔离及禁用 `ALL_PROXY`、`pull` 剔除 `optimizer.pt` 与未监听端口快速失败、`sync2gdrive` / `gdrive-pull` 可执行入口验证）。
  - 本机 DriveFS 缓存驱逐：`swift /Users/kael/.gemini/antigravity/brain/46611d22-d4b6-4d34-b83c-933193237ca5/scratch/evict_gdrive_cache.swift` -> `.tmp/` `92/92` 恢复纯在线（`3970.30 MB -> 0.00 MB`），`我的云端硬盘/hollyshit/` `63/66` 恢复纯在线（`3876.34 MB -> 0.04 MB`，仅 3 个 `.DS_Store` 跳过）。
- **交付与环境流向（Track 2）**：
  - 本机脚本：`/Users/kael/Library/Scripts/sync2gdrive`（`chmod +x`）、软链接 `/Users/kael/Library/Scripts/gdrive-pull -> sync2gdrive`。
  - 中央知识库指令文档：`/Users/kael/Library/XDG_Exile/gemini/kb/sync2gdrive.md`（同步 `#cmd /sync2gdrive` SOP）。
  - 关联待用户完成项：在 Clash Verge `Leeh13YypKC9.yaml` 的 `listeners:` 补齐 `7899 -> 🫙 大水管` 并重载，随后在本机终端执行 `HTTPS_PROXY=http://127.0.0.1:7899 /opt/homebrew/bin/colab-gdrive-auth catclever --local-only` 更新本机 `rclone` Drive OAuth 令牌。

- **实机全链路 `--dry-run` 终验（2026-12-07 00:26，经 `127.0.0.1:7899` `🫙 大水管`）**：
  - `rclone about gdrive_catclever: --json`：exit code `0`，授权生效（`total: 5.00 TB`, `used: ~384.5 GB`, `trashed: ~94.5 GB`）。
  - `sync2gdrive -p hollyshit --dry-run notebooks/HollyShit_Phase2_v3_and_Phase4_Gate3.ipynb`：exit code `0`，预检 `43.31 KB` 通过并完成单向 `rclone copyto --dry-run`（`43.307 KiB`）。
  - `gdrive-pull -p hollyshit --dry-run checkpoints/p1_v3/charencoder_pt_v3_step_36000`：准确命中安全护栏（剔除 `optimizer.pt` 后 `8 files, 1.38 GB >= 1.00 GB` 拦截，exit code `3`）。
  - `gdrive-pull -p hollyshit --dry-run data/corpus_planb_50k.jsonl /tmp/sync2gdrive_dryrun_corpus.jsonl`：exit code `0`，单文件 `15.54 MB` 通过 `127.0.0.1:7899` 完成 `rclone copyto --dry-run`。
