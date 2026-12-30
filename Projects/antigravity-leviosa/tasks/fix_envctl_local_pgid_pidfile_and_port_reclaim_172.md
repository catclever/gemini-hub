---
id: fix_envctl_local_pgid_pidfile_and_port_reclaim_172
title: envctl 本地进程组 PID 清理、端口安全回收与启动稳态校验
status: completed
priority: high
tags:
- envctl
- zellij
- lifecycle
- bugfix
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# envctl 本地进程组 PID 清理、端口安全回收与启动稳态校验

## 变更概述
彻底根治 macOS `script` 另开 PTY 导致 `zellij kill-session` 杀不干净子进程、反复产生孤儿进程占端口的问题：1) 本地启动时写入 `/tmp/envctl_<project>_<id>.pid`，stop/restart 时按 PID/进程组查杀并清理 pidfile；2) 端口归属检查与安全回收（仅清理匹配当前服务的孤儿监听器，无关进程绝不误杀并明确报出 PID/命令冲突）；3) 稳态 readiness 校验（等待端口就绪或捕获早期非零退出并附带日志尾行）。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - 沙箱语法检查与单测：`python3 -m py_compile scratch/envctl.py && python3 -m unittest discover -s scratch -p "test_envctl.py" -v` → **12/12 OK**（`0.064s`，新增 `test_process_matching_and_port_reclaim_safety` 与 `test_local_readiness_catches_fast_exit_and_writes_pid_file`）。
  - 安装后实时端到端验证（`envctl.py restart zoetrope -s stage --json`）：
    - 自动识别并清理脱管孤儿进程：**`cleaned_pids: [4894]`**。
    - `/tmp/envctl_zoetrope_stage.pid` 记录 `9319`，与 `lsof` / `ps` 中 `server.py` 的真实 `PID=9319, PGID=9319` 完全一致。
    - `curl http://127.0.0.1:18090/` → **`STAGE_HTTP=200`**，`status: "running", running: true`。
- **交付追踪**：
  - 已更新：[envctl.py](file:///Users/kael/.gemini/config/scripts/envctl.py)（保留 `+x` 权限），同步更新单测 [test_envctl.py](file:///Users/kael/.gemini/antigravity/brain/41f5e0d6-5517-4fcd-8131-f43c09c8fa8b/scratch/test_envctl.py)。
