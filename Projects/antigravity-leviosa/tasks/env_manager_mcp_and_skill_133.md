---
id: env_manager_mcp_and_skill_133
title: 实现 env-manager MCP Server 并更新 dev-server 技能
status: completed
priority: high
tags:
- mcp
- envctl
- skill
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 实现 env-manager MCP Server 并更新 dev-server 技能

## 任务目标与背景
实现全局 `env-manager` MCP Server (`~/.gemini/config/scripts/env_mcp_server.py`) 并注册至 `~/.gemini/config/mcp_config.json`，提供 `env_list`、`env_control`、`env_logs`、`env_register`、`env_unregister`、`env_pin` 工具，同时更新 `dev-server/SKILL.md` 将跨会话预览环境切换至统一引擎。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `/opt/homebrew/bin/uv run --offline --with mcp python3 .../scratch/test_env_mcp_server.py -v`：1 passed, 0 failed（覆盖 `env_register` / `env_pin` / `env_list` / `env_unregister` 全工具链路与独立 `project` 字段）。
   - 语法及真实脚本导入校验：`uv run --offline --with mcp python3 -c "import sys; sys.path.insert(0, '/Users/kael/.gemini/config/scripts'); import env_mcp_server"`（见本轮校验）。
2. **交付与环境流向**：
   - 已部署 `~/.gemini/config/scripts/env_mcp_server.py` 并备份/更新 `~/.gemini/config/mcp_config.json` 注册 `env-manager`；已更新 `~/.gemini/config/plugins/dev-team/skills/dev-server/SKILL.md` 纳入跨会话 `env-manager` MCP SOP。
