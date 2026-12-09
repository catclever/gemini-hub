---
id: fix_pve_summary_worker_ssh_quoting_023
title: Fix single-quote shell escaping bug in run_pve_summary_worker SSH command
status: completed
priority: high
tags:
- bugfix
- backend
- ssh
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与原因
点击仅存在于 PVE 的模型（如 `models--bartowski--L3-8B-Stheno-v3.2-GGUF`）的 AI 简析时，`run_pve_summary_worker` 构造远端命令使用了 `f"python3 -c '{remote_python_code}'"`，而 `remote_python_code` 内部包含单引号（`'worker'`、`'utf-8'` 等），被远端 POSIX shell 提前闭合引号导致 Python 语法报错（exit code 1），且未捕获 `CalledProcessError.output`。

## 修复内容
- 在 `/Users/kael/Library/Services/hf-model-manager/main.py` 的 `run_pve_summary_worker`（第 1417 行）改用 `f"python3 -c {shlex.quote(remote_python_code)}"` 安全转义；
- 补充 `except subprocess.CalledProcessError` 以截断透传真实远端输出/错误信息。

## 验证结论
- `.venv/bin/python -m py_compile main.py` 编译通过（exit `0`）；
- 实测调用 `extract_context_from_pve("models--bartowski--L3-8B-Stheno-v3.2-GGUF", "models", cfg)` 成功连接 PVE 并返回上下文 JSON，输出 `EXTRACT_OK models--bartowski--L3-8B-Stheno-v3.2-GGUF`（exit `0`）。
