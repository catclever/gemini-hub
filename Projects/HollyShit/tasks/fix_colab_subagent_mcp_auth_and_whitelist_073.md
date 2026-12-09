---
id: fix_colab_subagent_mcp_auth_and_whitelist_073
title: 修复 colab 子代理 MCP 工具白名单并打通远端鉴权与权限放行
status: completed
priority: medium
tags:
- colab
- mcp
- infra
session: conversation://ddb3b1a0-ade2-4ed0-a5c4-b915c76eecd8
---

# 修复 colab 子代理 MCP 工具白名单并打通远端鉴权与权限放行

## 任务目标与背景
已定位并修复 `~/.gemini/config/plugins/colab-agent/agents/colab.md` 中 `tools:` 白名单遗漏 `call_mcp_tool` 导致 10 个 Colab Lazy MCP 工具不可见的问题，同时补充了 Lazy MCP 调用说明与无头内核禁用 `drive.mount`/`userdata.get` 约束。\n\n**实测进展**：重新派发 `colab` 子代理后，已成功挂载 `call_mcp_tool`、读取 `/Users/kael/.gemini/antigravity/mcp/colab/*.json` 并将 `tools/call` 发往 `https://colaboratory.googleapis.com/mcp`。\n\n**待解决的两个阻塞（需用户选定落地路线后推进）**：\n1. **OAuth / 鉴权缺失 (`Unauthorized`)**：`colab/list_runtimes` 返回 `calling \"tools/call\": sending \"tools/call\": Unauthorized`。`https://colaboratory.googleapis.com/mcp` 支持匿名拉取 `tools/list`，但不支持 MCP DCR 自动登录，`tools/call` 需携带 Google OAuth 2.0 Bearer Token（`https://www.googleapis.com/auth/colaboratory`）与 `x-goog-user-project`；本机当前尚未安装 `gcloud` 与 `colab` CLI（已有 `uv`/`uvx`）。\n2. **子代理 MCP 权限弹窗 60s 超时**：`colab/get_subscription` 与 `colab/list_runtime_specs` 在后台子代理窗格触发 MCP 权限审批后因不可见而 60s 超时，后续需在 Antigravity 权限设置中放行 `mcp(colab/*)` 或改走已放行的本地 Stdio MCP 封装。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

\n### 路线 1 落地进展 (`google-colab-cli` 本地 Stdio MCP 封装)\n- 已通过 `uv tool install google-colab-cli` 安装 `google-colab-cli==0.8.0`（可执行路径：`/Users/kael/.local/bin/colab` / `/Users/kael/Library/XDG/bin/colab`）。\n- 已新建本地 Stdio MCP Server 脚本 `~/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py`（封装 16 个核心命令：`colab_sessions`, `colab_usage`, `colab_status`, `colab_new`, `colab_exec`, `colab_run`, `colab_install`, `colab_drivemount`, `colab_upload`, `colab_download`, `colab_ls`, `colab_rm`, `colab_url`, `colab_log`, `colab_restart_kernel`, `colab_stop`，内含 #064 安全注释与 32KB 输出头尾截断）。\n- 已运行 `uv run ~/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py --self-test` 验证通过（`status: ok`, `tool_count: 16`）。\n- 已更新 `~/.gemini/config/plugins/colab-agent/agents/colab.md`，将 `mcpServers` 切换为本地 `uv run` Stdio 服务并同步 16 个 `colab_*` 工具操作规范与 `drivemount` TTY 提示。\n- 正在校验 `colab sessions` 登录鉴权状态。

\n### 实测验证更新 (2026-11-19 13:48)\n- **CLI OAuth 钥匙串鉴权已通**：`OAUTHLIB_RELAX_TOKEN_SCOPE=1 /Users/kael/.local/bin/colab usage` 退出码 `0`，实测返回 `Current balance: 1465.27 compute units | Usage rate: 1.94/hr | Active assignments: 1`。\n- **本地 Stdio MCP Schema 生成已通**：Antigravity 已成功拉起 `colab_cli_mcp.py`，并在 `/Users/kael/.gemini/antigravity/mcp/colab/` 生成全部 16 个 `colab_*.json` 工具 Schema（含 `colab_sessions`, `colab_usage`, `colab_new`, `colab_exec`, `colab_drivemount` 等）。\n- **残留卡点**：已从 `colab.md` 移除显式 `tools:` 白名单（保留 `inheritMcp: false`），但当前会话派发 `colab` 子代理仍报 `unknown component: tool "call_mcp_tool" not found in registry`（疑似当前会话缓存了旧的 agent 定义）。待用户在 Customizations 重载 `colab-agent` 插件或新开会话后完成最终端到端验收。

\n## 验证结论 (2026-11-19 20:41 端到端闭环验收通过)\n- **质量与功能验证**：\n  1. 本地依赖与封装自检：`uv tool install google-colab-cli`（`0.8.0`），`uv run ~/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py --self-test` 通过（`status: ok`, `tool_count: 16`），`python3 -m py_compile` 退出码 `0`（已永久注入 `OAUTHLIB_RELAX_TOKEN_SCOPE=1`）；\n  2. `colab` 子代理端到端实测：16 个 `colab_*` Lazy MCP 工具全部正常挂载且无弹窗超时，`call_mcp_tool(ServerName="colab", ToolName="colab_sessions", Arguments={})` 返回 `exit_code: 0`（`No active sessions found on server.`），`colab_usage` 返回 `exit_code: 0`（`Current balance: 1453.47 compute units | Usage rate: 0.00/hr | Active assignments: 0`）。\n- **配置交付路径**：\n  - `~/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py`\n  - `~/.gemini/config/plugins/colab-agent/agents/colab.md`
