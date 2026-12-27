---
id: fix_envctl_pve_remote_tilde_expansion_165
title: 修复 envctl.py PVE 远端波浪号路径展开问题
status: completed
priority: high
tags:
- envctl
- pve
- bugfix
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 修复 envctl.py PVE 远端波浪号路径展开问题

## 变更概述
修复 envctl.py 中 PVE 远端 SSH 命令因 shlex.quote 阻止 ~ 展开导致 pve_test_sync.sh 与远端 ~/ 配置文件/工作目录无法定位的问题。改为通过 _remote_shell_path_expr() 在远端展开 "$HOME"/...，避免在 Mac 本地调用 os.path.expanduser() 错误展开为 /Users/kael/...。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量验证**：
  - 沙箱语法检查与单测：`python3 -m py_compile scratch/envctl.py && python3 -m unittest discover -s scratch -p "test_envctl.py" -v` → **8/8 OK**（`0.049s`，新增 `test_remote_pve_tilde_expansion` 覆盖 `~`、`~/...`、含空格路径、`cwd` 及 `get_config_attach_command` 远端路径）。
  - 安装后语法检查：`python3 -m py_compile /Users/kael/.gemini/config/scripts/envctl.py` → exit `0`。
  - PVE 远端实测：`ssh -o BatchMode=yes -o ConnectTimeout=5 Antigravity 'bash -n "$HOME"/.gemini/config/scripts/pve_test_sync.sh && echo "REMOTE_SCRIPT_OK=$HOME/.gemini/config/scripts/pve_test_sync.sh"'` → exit `0`，输出 `REMOTE_SCRIPT_OK=/root/.gemini/config/scripts/pve_test_sync.sh`。
- **交付追踪**：
  - 修改前已确认 live 与 scratch 副本 `diff -u` 为空。
  - 已更新：[envctl.py](file:///Users/kael/.gemini/config/scripts/envctl.py)（保留 `+x` 权限），同步更新测试 [test_envctl.py](file:///Users/kael/.gemini/antigravity/brain/41f5e0d6-5517-4fcd-8131-f43c09c8fa8b/scratch/test_envctl.py)。
