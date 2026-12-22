---
id: envctl_and_mcp_config_files_support_146
title: 扩展 envctl 与 env-manager MCP 支持项目及全局常用配置文件
status: completed
priority: high
tags:
- envctl
- mcp
- configs
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 扩展 envctl 与 env-manager MCP 支持项目及全局常用配置文件

## 任务目标与背景
扩展 `envctl.py` 与 `env_mcp_server.py` 以支持项目级及全局 (`_global`) 常用配置文件声明与管理（`configs` 数组、`project` 与 `pinned` 字段、`register-config` / `unregister --kind config` / `pin --kind config` / `config-attach-cmd` 及 MCP 工具 `env_register_config` / `env_unregister_config`）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `python3 .../scratch/test_envctl.py -v`：`6 passed, 0 failed`（含配置文件注册、跨项目 `_global` 映射到 `global`、保存服务不覆盖 `configs`、Pin 切换与 PVE SSH 编辑命令生成）。
   - `uv run --offline --with mcp python3 .../scratch/test_env_mcp_server.py -v`：`2 passed, 0 failed`（含 `env_register_config` / `env_pin(kind='config')` / `env_unregister_config`）。
   - 实机 `python3 ~/.gemini/config/scripts/envctl.py list --no-pve --json` 退出码 `0`。
2. **交付与环境流向**：
   - 已更新部署 `~/.gemini/config/scripts/envctl.py` 与 `~/.gemini/config/scripts/env_mcp_server.py`。
