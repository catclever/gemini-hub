---
id: switch_sync2gdrive_default_proxy_to_045
title: 将 sync2gdrive 默认代理端口切换为 7891 避开 Verge Socks 预留位
status: completed
priority: medium
tags:
- sync2gdrive
- clash-verge
- rclone
session: conversation://46611d22-d4b6-4d34-b83c-933193237ca5
---

# 将 sync2gdrive 默认代理端口切换为 7891 避开 Verge Socks 预留位

## 变更概述
用户将 Clash Verge `Leeh13YypKC9.yaml` 中的 `gdrive-pipe-proxy` 端口从 `7899`（避开 `verge.yaml` 预留 `verge_socks_port: 7899`）改为 `7891` 并重载配置后，将 `/Users/kael/Library/Scripts/sync2gdrive` 的 `DEFAULT_PROXY_URL` 与全部提示/帮助文案（8 处）、`/Users/kael/Library/XDG_Exile/gemini/kb/sync2gdrive.md`（4 处）以及测试脚本 `/Users/kael/.gemini/antigravity/brain/46611d22-d4b6-4d34-b83c-933193237ca5/scratch/test_sync2gdrive.py` 同步更新为 `127.0.0.1:7891`。

## 验证结论
- **质量与功能验证（Track 1）**：
  - 端口监听检查：`socket.connect_ex(("127.0.0.1", 7891)) -> 0`，确认 Clash Verge `7891` 监听已就绪。
  - 残留引用检查：`/Users/kael/Library/Scripts/sync2gdrive` 检出 `7899` 残留 `0` 处；`/Users/kael/Library/XDG_Exile/gemini/kb/sync2gdrive.md` 检出 `7899` 残留 `0` 处。
  - 单元测试：`python3 /Users/kael/.gemini/antigravity/brain/46611d22-d4b6-4d34-b83c-933193237ca5/scratch/test_sync2gdrive.py` -> **Ran 6 tests in 2.316s — OK**（6/6 通过，含 `DEFAULT_PROXY_URL == "http://127.0.0.1:7891"` 与 `sync2gdrive --help` / `sync2gdrive push --help` 断言）。
  - 实机 `--dry-run` 连通性：`gdrive-pull -p hollyshit --dry-run data/corpus_planb_50k.jsonl /tmp/sync2gdrive_dryrun_7891.jsonl` -> exit code `0`，通过 `proxy=http://127.0.0.1:7891` 完成 `rclone copyto --dry-run`（`15.538 MiB`）。
- **交付与环境流向（Track 2）**：
  - 本机脚本：`/Users/kael/Library/Scripts/sync2gdrive`（`/Users/kael/Library/Scripts/gdrive-pull -> sync2gdrive`）。
  - 中央知识库文档：`/Users/kael/Library/XDG_Exile/gemini/kb/sync2gdrive.md`。
  - 看板卡片：`/Users/kael/Library/XDG_Exile/gemini/Projects/gemini/tasks/switch_sync2gdrive_default_proxy_to_045.md`（未提交远程仓库，仅本地落盘）。
