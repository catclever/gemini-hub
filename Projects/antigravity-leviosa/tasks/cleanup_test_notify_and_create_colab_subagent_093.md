---
id: cleanup_test_notify_and_create_colab_subagent_093
title: 清理废弃 test-notify 服务源码并封装全局独占 Colab MCP 的专职 colab 子代理
status: completed
priority: medium
tags:
- mcp
- subagent
- colab
- cleanup
session: conversation://db273214-c6ad-4331-b17c-79483bd5d485
---

# 清理废弃 test-notify 服务源码并封装全局独占 Colab MCP 的专职 colab 子代理

## 变更概述
从全局 mcp_config.json 移除废弃的 test-notify 与全局 colab 配置，清理 test_mcp_notify.py 源码及项目级 mcp(colab/*) 残留规则；新增 ~/.gemini/config/plugins/colab-agent/ 全局插件包（仅封装 agents/colab.md，设 subagent: true、mainAgent: false、inheritMcp: false 并以 YAML sequence 挂载 colaboratory.googleapis.com/mcp），实现主代理零上下文污染、专职子代理按需独占调用 Colab。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论

### 1. 质量验证（实测输出与检查凭证）
- **配置与源码清理检查**：
  - 检查 `/Users/kael/.gemini/config/mcp_config.json`：仅保留 `knowledge-manager` 与 `kanban-task-manager`，已移除 `test-notify` 与 `colab`。
  - 检查 `/Users/kael/.gemini/antigravity/project_mcp.json`：`knownServers` 与 `serverPolicies` 仅含 4 个全局服务（`gemini-api_gemini-api-docs`、`kanban-task-manager`、`knowledge-manager`、`science_biomolecular_structure_viewer_mcp`），无 `colab` 或 `test-notify` 残留。
  - 执行 `test ! -e /Users/kael/.gemini/config/scripts/test_mcp_notify.py && test ! -e /Users/kael/.gemini/config/agents/colab.md && echo CLEAN_OK` -> 输出 `CLEAN_OK`（退出码 `0`）。
- **LanguageServer ConnectRPC 实时探测（CDP 9222 -> `https://127.0.0.1:55560`）**：
  - `LanguageServerService/GetAllPlugins` 返回 `colab-agent` 插件：`disabled: false`、`isGlobal: true`、`mcp: []`（无全局插件级 MCP 泄露）、`skills: []`、`agents` 含 1 项：
    - `path`: `file:///Users/kael/.gemini/config/plugins/colab-agent/agents/colab.md`
    - `agent`: `name: "colab"`, `subagent: true`, `mainAgent: false`, `pluginName: "colab-agent"`
    - `customizationDiscovery.mcp`: `inheritUser: false`, `servers: [{ serverName: "colab", serverUrl: "https://colaboratory.googleapis.com/mcp" }]`
    - `mixinConfig.tools`: `read_file`, `edit_file`, `write_file`, `run_command`, `manage_task`, `search_web`, `send_message`
  - `LanguageServerService/GetMcpServerStates` 返回严格 4 个就绪（`MCP_SERVER_STATUS_READY`）全局 MCP：`gemini-api_gemini-api-docs`（2 tools）、`kanban-task-manager`（5 tools）、`knowledge-manager`（4 tools）、`science_biomolecular_structure_viewer_mcp`（9 tools），零 `colab` 与 `test-notify`。

### 2. 交付追踪
- **全局插件目录**：`/Users/kael/.gemini/config/plugins/colab-agent/`（含 `plugin.json` 与 `agents/colab.md`；不设插件根目录 `mcp_config.json`）。
- **全局配置**：`/Users/kael/.gemini/config/mcp_config.json`、`/Users/kael/.gemini/antigravity/project_mcp.json`；已清理 `/Users/kael/.gemini/config/scripts/test_mcp_notify.py` 与旧独立路径 `/Users/kael/.gemini/config/agents/colab.md`。
- **源码仓库状态**：执行 `git -C /Users/kael/Projects/antigravity-leviosa status --short` 输出为空（工作区保持纯净）。

### 3. 路线 1 端到端实测补充验证（`eager: true` 探测 + `colab` 子代理实跑）
- **配置解析验证**：将 16 个 `colab_*` 工具写入 `agents/colab.md` 的 `mcpServers[].tools.<name>.eager: true` 后，经 `GetAllPlugins` 确认 16 项均被解析进 `customizationDiscovery.mcp.servers[0].toolConfig`。
- **子代理端到端实跑（`invoke_subagent(TypeName="colab")`，`2ac17a90-8df0-4ae1-87f9-044f84f12abf`）**：
  - 子代理运行时声明 9 个原生工具（含 `call_mcp_tool`、`list_resources`、`read_resource`、`read_file`、`search_web`、`generate_image`、`send_message`、`manage_task`、`schedule`）；`eager: true` 在自定义子代理内未生效，16 个 `colab_*` 工具仍全部以 Lazy 方式注入 `<mcp_servers>`。
  - 通过 `call_mcp_tool(ServerName="colab", ToolName="colab_usage")` **端到端调用成功（`exit_code: 0`）**，返回真实账户数据（`Current balance: 1458.81 compute units / Usage rate: 1.94/hr / Active assignments: 1`）。
  - `call_mcp_tool(ServerName="colab", ToolName="colab_sessions")` 因后台未预放行 `mcp(colab/*)` 权限触发 60s 审批超时。
- **收尾清理**：已移除 `agents/colab.md` 中未在运行时生效的 16 项 `eager: true` 冗余配置，恢复第 5 条为 Lazy `call_mcp_tool` 调用指引，并清理临时验证子代理 `2ac17a90-8df0-4ae1-87f9-044f84f12abf`。
