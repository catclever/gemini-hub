---
id: fix_envctl_local_held_pane_exited_detection_166
title: 修复 envctl.py 本地 Zellij 已退出会话误报 running 问题
status: completed
priority: high
tags:
- envctl
- zellij
- bugfix
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 修复 envctl.py 本地 Zellij 已退出会话误报 running 问题

## 变更概述
修复 envctl.py 中本地 Zellij 会话因 held pane 保留导致命令退出后仍误报 running: true 的问题。在 list_local_zellij_sessions() 中仅针对托管的 [project] env* 会话调用 zellij action list-panes -a --json 探测真实终端 pane 退出状态，并透传 exit_status；start 遇到已退出会话时自动 kill 并重拉起，不再误判 already_running。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - 沙箱语法检查与单测：`python3 -m py_compile scratch/envctl.py && python3 -m unittest discover -s scratch -p "test_envctl.py" -v` → **9/9 OK**（`0.050s`，新增 `test_local_held_exited_pane_detected_not_running` 覆盖 `exited`、`exit_status`、`fail-open`、仅探测托管会话以及 `start` 遇到已退出会话自动 `kill` 并重启）。
  - 安装后实时验证：`python3 /Users/kael/.gemini/config/scripts/envctl.py list --no-pve --json` → 退出码 `0`：
    - `Rameau` `tunnel`：`status: "exited", running: false, exit_status: 255`（修复前误报 `running: true`）。
    - `zoetrope` `stage`：`status: "exited", running: false, exit_status: 1`（额外发现其 Zellij 会话自 12/26 起因端口被 12/24 孤儿进程 `PID 12350/12351` 占用而退出，修复前也误报 `running: true`）。
  - 单次探测开销实测：`zellij --session "[Rameau] env-tunnel" action list-panes -a --json` → `22.5ms`。
- **交付追踪**：
  - 已更新：[envctl.py](file:///Users/kael/.gemini/config/scripts/envctl.py)（保留 `+x` 权限），同步更新单测 [test_envctl.py](file:///Users/kael/.gemini/antigravity/brain/41f5e0d6-5517-4fcd-8131-f43c09c8fa8b/scratch/test_envctl.py)。
