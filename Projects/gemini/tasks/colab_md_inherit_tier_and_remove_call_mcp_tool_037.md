---
id: colab_md_inherit_tier_and_remove_call_mcp_tool_037
title: 'Fix colab.md to model: inherit, remove crash-prone call_mcp_tool from tools,
  and sync KB'
status: completed
priority: high
tags:
- colab
- mcp
- subagent
session: 15117921-db17-4c92-8bae-abfa3d67afff
---

# Fix colab.md to model: inherit, remove crash-prone call_mcp_tool from tools, and sync KB

## 变更概述
Removed crash-prone - call_mcp_tool from ~/.gemini/config/plugins/colab-agent/agents/colab.md while preserving model: inherit and tools: [read_file, manage_task], verified live GetAllPlugins and MCP discovery, and updated kb/colab_pve_resident_subagent_architecture.md.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **质量与加载验证**:
  - `ruby --disable-gems -ryaml` 校验 `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/agents/colab.md` frontmatter 通过：`{"name"=>"colab", "model"=>"inherit", "tools"=>["read_file", "manage_task"], "inheritMcp"=>false}`。
  - CDP `ls.getAllPlugins({ workspaceUris: ["file:///Users/kael/Library/XDG_Exile/gemini"] })`（`debug_probe.js`）实时返回：`pluginName: "colab-agent"`、`version: "2.0.0"`、`agents[0].agent.name: "colab"`、`modelTier: 1`（`MODEL_TIER_INHERIT`）、`mixinConfig.tools` 仅包含 `read_file` / `manage_task` / `send_message`（不含会触发 `unknown component: tool "call_mcp_tool" not found in registry` 崩溃的 `call_mcp_tool`），且 `customizationDiscovery.mcp` 为 `inheritUser: false`、`servers[0].serverName: "colab"`（`uv run /Users/kael/.gemini/config/plugins/colab-agent/scripts/colab_cli_mcp.py`）。
  - `project_permissions_api.js` `discoverConfiguredMcpServersWithMeta` 校验返回 `serverMeta.colab = {"scope": "subagent", "agentName": "colab", "pluginName": "colab-agent"}`。
  - 知识库已通过 `knowledge-manager:kb_record` 更新 `~/.gemini/Projects/gemini/kb/colab_pve_resident_subagent_architecture.md` 并同步 `kb/knowledge.md`（经 `kb_read` 回读确认）。
- **交付状态与前置条件**:
  - 本地配置已即时生效（本仓库为配置工作区）；已有会话 `[9d26d51e](conversation://9d26d51e-f955-47d5-9543-cf820d764bd5)` 因会话启动时冻结了 `<subagents>` 白名单，需新开一个兼容模型会话（如 Gemini 4 Neon）才能调度 `colab`；此外 `pve_bridge` 依赖 Mac 可达 PVE `172.16.51.19`（`09:10` 时本机为 `10.99.100.72` 且 `172.16.51.19` 超时）。

### 补充实证对照验证 (`2026-12-03 10:50–10:51`)
- 对照 `[9d26d51e](conversation://9d26d51e-f955-47d5-9543-cf820d764bd5)` 子代理 `4984ef1c`（`10:42:44` 仅获 5 工具、缺 `call_mcp_tool`）与本会话保持 `colab.md` 未改动（`model: inherit`、`tools: [read_file, manage_task]`）实测派发两轮只读探针：
  - `08507e95`（`Model="flash"`，运行模型 `gemini-4-hydrogen-xhigh`）与 `d6ab8870`（`Model="inherit"`，运行模型 `gemini-4-hydrogen-xhigh`）均成功拿到完整 6 工具（`read_file`、`manage_task`、`send_message`、**`call_mcp_tool`**、`list_resources`、`read_resource`）及 `<mcp_servers>` `# colab` 全部 23 个 Lazy 工具。
- 核对 `/Users/kael/.gemini/antigravity/mcp/colab/` 目录精确时间戳：`ls -lT` 显示全部 23 个 JSON Schema 均于 `Dec 3 10:42:44 2026` 生成，与 `4984ef1c` 启动时刻（`10:42:44+08:00`）同一秒重合，且已于事后清理全部临时探针子代理。
- 已同步修正 KB [colab_pve_resident_subagent_architecture.md](file:///Users/kael/Library/XDG_Exile/gemini/Projects/gemini/kb/colab_pve_resident_subagent_architecture.md)（更正旧会话热重载结论，记录冷启动竞态与 `- call_mcp_tool` 报错红线）。
