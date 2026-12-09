---
id: colab_parent_hint_and_hollyshit_dup_grant_036
title: Add parent anti-hallucination hint to colab.md description and allow colab
  on duplicate HollyShit project
status: completed
priority: medium
tags:
- colab
- mcp
- permissions
session: 15117921-db17-4c92-8bae-abfa3d67afff
---

# Add parent anti-hallucination hint to colab.md description and allow colab on duplicate HollyShit project

## 变更概述
1. Updated `config/plugins/colab-agent/agents/colab.md` YAML `description` (double-quoted) with an explicit `IMPORTANT FOR PARENT AGENT` notice explaining that `colab` MCP is intentionally subagent-private (`inheritMcp: false`) and never appears in parent `<mcp_servers>`, so parent agents must not assume `colab` is disabled and should always delegate Colab work via `invoke_subagent`.
2. Invoked `project_permissions_api.js` `action: "save_mcp_policy"` for duplicate HollyShit project `fc3092c6-f160-47e5-963b-0fe37f28679d` (`"/Users/kael/workbench/HollyShit"`), adding `colab: true` overrides to `/Users/kael/.gemini/antigravity/project_mcp.json` (`projects` + `byName`) and replacing `deny: ["mcp(colab/*)"]` with `allow: ["mcp(colab/*)"]` in `fc3092c6-f160-47e5-963b-0fe37f28679d.json`.

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- **YAML 语法与子代理发现校验**:
  - `ruby --disable-gems -ryaml` 解析 `/Users/kael/Library/XDG_Exile/gemini/config/plugins/colab-agent/agents/colab.md` frontmatter 通过（exit 0，捕获并修复了先前未加引号的 `:` 导致的 `Psych::SyntaxError`）。
  - `node -e "...discoverConfiguredMcpServersWithMeta(...)"` 实测返回 `serverMeta.colab = { "scope": "subagent", "agentName": "colab", "pluginName": "colab-agent" }`，subagent 私有 MCP 发现正常。
- **权限策略持久化与项目授权落盘校验**:
  - 调用 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/project_permissions_api.js` 的 `save_mcp_policy`（`serverName: "colab"`, `projectId: "fc3092c6-f160-47e5-963b-0fe37f28679d"`, `projectName: "/Users/kael/workbench/HollyShit"`, `projectEnabled: true`）返回 `success: true`。
  - 检查 `/Users/kael/.gemini/antigravity/project_mcp.json`：已新增 `projects["fc3092c6-f160-47e5-963b-0fe37f28679d"].overrides.colab = true` 与 `byName["/users/kael/workbench/hollyshit"].overrides.colab = true`，原 `32679b8d-ff04-4c78-8a3b-b66a04fddb16` (`HollyShit`) 保留 `colab: true`。
  - 检查 `/Users/kael/.gemini/config/projects/fc3092c6-f160-47e5-963b-0fe37f28679d.json`：原 `deny: ["mcp(colab/*)"]` 已移除，改为 `allow: ["mcp(colab/*)"]`；`/Users/kael/.gemini/config/projects/32679b8d-ff04-4c78-8a3b-b66a04fddb16.json` 保留 `allow: [..., "mcp(colab/*)"]`。
- **交付状态**: 本地配置直生效，无需 git commit/push；未修改 `antigravity-leviosa` 扩展代码。
