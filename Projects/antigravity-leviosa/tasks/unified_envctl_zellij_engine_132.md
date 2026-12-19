---
id: unified_envctl_zellij_engine_132
title: 实现统一 Mac+PVE Zellij 环境管理引擎 envctl.py
status: active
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
