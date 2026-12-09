---
id: config_colab_mcp_on_demand_092
title: 接入 Google Colab 远程 MCP 并配置为全局默认按需（仅 HollyShit 启用）
status: completed
priority: medium
tags:
- mcp
- colab
- config
session: conversation://db273214-c6ad-4331-b17c-79483bd5d485
---

# 接入 Google Colab 远程 MCP 并配置为全局默认按需（仅 HollyShit 启用）

## 变更概述
在全局 ~/.gemini/config/mcp_config.json 接入 Google Colab 官方远程 MCP (https://colaboratory.googleapis.com/mcp)，并在 ~/.gemini/antigravity/project_mcp.json 将其设为 ⚡ 默认按需（defaultEnabled: false）且仅为 HollyShit 项目开启专属放行。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `~/.gemini/config/mcp_config.json` 已接入 `"colab": { "url": "https://colaboratory.googleapis.com/mcp" }` 并经 `read_file` 与 LanguageServer 实机解析校验。
   - 调用 `worker/project_permissions_api.js` (`action=save_mcp_policy`) 将 `colab` 设为 `defaultEnabled: false` 并为 `HollyShit` (`32679b8d-ff04-4c78-8a3b-b66a04fddb16`) 写入 `projectEnabled: true`，实测返回 `success: true, totalProjects: 45`；核验 `HollyShit` 项目配置文件无 `mcp(colab/*)` 拦截规则。
   - CDP 实机重载（`CDP:9222`）巡检 `GetMcpServerStates` 显示 `colab` 状态为 `MCP_SERVER_STATUS_READY`（10 tools），且 `🔌 MCP 服务隔离` UI 列表实时展示 `colab`（`enabled: false`, `defaultEnabled: false`），顶栏 Tooltip 准确提示 `MCP 服务: 5/6 可用 (已隔离 1 项)`。
2. **交付与环境流向**：配置落盘于 `~/.gemini/config/mcp_config.json`、`~/.gemini/antigravity/project_mcp.json` 及 `~/.gemini/config/projects/*.json`（工作区源码目录 0 改动）。
