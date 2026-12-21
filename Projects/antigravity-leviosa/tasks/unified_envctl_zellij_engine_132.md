---
id: unified_envctl_zellij_engine_132
title: 实现统一 Mac+PVE Zellij 环境管理引擎 envctl.py
status: completed
priority: high
tags:
- envctl
- zellij
- pve
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 实现统一 Mac+PVE Zellij 环境管理引擎 envctl.py

## 任务目标与背景
实现跨会话统一的 Mac + PVE Zellij 服务管理核心引擎 (`~/.gemini/config/scripts/envctl.py`)，并小幅扩展 `~/.gemini/config/scripts/pve_test_sync.sh` 支持可选 `-s <service>` 参数（默认 `env` 向下兼容）。支持 `~/.gemini/Projects/<project>/services.json`（含独立 `project` 字段与 `pinned` 字段，并向下兼容 `IRON_RULES.md` 的 `PVE-Dev-Server-Cmd:`），Mac 本地通过 `zellij attach -b` + `script -q -F` 落盘日志，PVE 复用 SSH ControlMaster 单次批量拉取状态，并补齐单元测试。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `python3 .../scratch/test_envctl.py -v`：5 passed, 0 failed（覆盖服务注册、独立 `project` 字段、`pinned` 切换、`IRON_RULES.md` `PVE-Dev-Server-Cmd` 兜底与 Pin 落盘、活跃 Zellij 会话自动发现与 EXITED 过滤、已运行跳重启、ANSI 日志清洗）。
   - Mac 实测 `zellij attach -b` + `script -q -F` 日志落盘与清理通过；实机 `python3 ~/.gemini/config/scripts/envctl.py list --json` 退出码 `0`，`pve_reachable: true`，成功发现并结构化返回 PVE 运行中的 `[psy_garden] env` 会话。
2. **交付与环境流向**：
   - 已部署 `~/.gemini/config/scripts/envctl.py` 与 `~/.gemini/config/scripts/pve_test_sync.sh`（支持 `-s <service>` 与 `--no-sync`），并已 `scp` 同步至 `Antigravity:~/.gemini/config/scripts/pve_test_sync.sh`。
