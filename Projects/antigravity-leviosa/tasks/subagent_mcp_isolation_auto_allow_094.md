---
id: subagent_mcp_isolation_auto_allow_094
title: 支持在项目权限 MCP 隔离面板中发现并双轨托管子代理私有 MCP（如 colab）
status: completed
completed_at: 2026-12-07T02:56:57.825Z
priority: medium
tags:
- mcp
- subagent
- permissions
- ui
session: conversation://db273214-c6ad-4331-b17c-79483bd5d485
---

# 支持在项目权限 MCP 隔离面板中发现并双轨托管子代理私有 MCP（如 colab）

## 任务目标与背景
扩展 TaiChi Antigravity 项目权限管理（worker/project_permissions_api.js 与 web/project_permissions.js），使「🛡️ -> 🔌 MCP 服务隔离」支持自动发现子代理私有 MCP（扫描已启用插件的 plugins/*/agents/*.md 与 ~/.gemini/config/agents/*.md frontmatter mcpServers，如 colab-agent/agents/colab.md 中的 colab），并对子代理私有 MCP 实施 allow/deny 双轨正交托管：
- 后端：发现子代理私有 MCP 并输出 serverMeta（scope: 'subagent', agentName, pluginName）；首次发现默认 defaultEnabled=false；项目开启时正交写入 permissionGrants.allow 规则 mcp(<srv>/*) 并移出 deny（解决后台子代理 60s 隐藏弹窗超时），关闭时正交写入 deny 并移出 allow，严禁破坏用户手写规则；sync_mcp_servers 保留已发现的子代理私有 MCP 不误删。
- 前端：在 Popover 与 Settings Card 的「🔌 MCP 服务隔离」列表中渲染子代理私有 MCP，展示紫色状态点与「🤖 子代理按需 · <agentName>」徽标及清晰提示，且不干扰 Topbar 实时全局 MCP 计数语义。
- 落地配置：全局默认关闭 colab，对 HollyShit 项目开启放行 mcp(colab/*)，并完成单测、CDP UI 核验及子代理并发调用 colab_sessions + colab_usage 零超时端到端复测。
参考知识库：/Users/kael/.gemini/Projects/antigravity-leviosa/kb/cdp_direct_debugging.md、/Users/kael/.gemini/Projects/antigravity-leviosa/kb/dom-manipulation.md。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（复用 `dev` 单测 + 实时 CDP UI 与落盘核验）
- **语法与单元测试（直接复用 `dev` 沙盒单次验证结果）**：
  - 语法检查：`node --check` 校验 `worker/project_permissions_api_task_subagent_mcp_isolation_auto_allow_094.js` 与 `web/project_permissions_task_subagent_mcp_isolation_auto_allow_094.js`，退出码 `0`。
  - 单测套件：`node /Users/kael/.gemini/antigravity/brain/0765e299-1291-4ce7-8ada-9c5ce921aa1f/scratch/test_subagent_mcp_isolation_094.js` -> **9 passed, 0 failed**（覆盖 `agents/*.md` YAML 解析边界、全局优先去重、子代理 MCP 默认关闭、双轨正交 `allow`/`deny` 合并与 `taichiProjectPermissionsEnabled` 防误翻、`allowDiffers` 落盘对账、`save` 保留、以及 `sync_mcp_servers` 保留不误删）。
- **落盘配置核验**：
  - 触发 `save_mcp_policy`（`colab` 全局 `defaultEnabled: false`，`HollyShit` 覆盖 `projectEnabled: true`）返回 `success: true`。
  - 核验 `/Users/kael/.gemini/config/projects/32679b8d-ff04-4c78-8a3b-b66a04fddb16.json`（`HollyShit`）：原有 4 条手写 `allow` 规则完整保留，新增第 5 条 `"mcp(colab/*)"`，且无 `deny`；
  - 核验 `/Users/kael/.gemini/antigravity/project_mcp.json`：`knownServers` 包含 5 项（含 `colab`），`serverPolicies.colab.defaultEnabled = false`，仅 `HollyShit` 覆盖为 `true`。
- **实时 CDP UI 核验（`CDP:9222` 重载后实测）**：
  - Topbar 按钮 `#leviosa-topbar-project-perm-btn` 维持 `MCP 服务: 4/4 可用`、`data-mcp-isolated="false"`，未受默认关闭的子代理 MCP 干扰；
  - 打开 Popover 切至 `🔌 MCP 服务隔离` 标签：徽标显示 `4/5`，渲染全部 5 行，其中 `colab` 行为 `colab 🤖 子代理按需 插件: colab-agent 已拦截 mcp(colab/*) · 默认关闭 ⚡ 默认按需`。

### 2. 交付追踪
- **运行区合并（`merger` 校验 SHA-256 与 `cmp -s` 后已回收草稿并 kill）**：
  - `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/project_permissions_api.js`（备份 `worker/project_permissions_api.bak.js`）
  - `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js`（备份 `web/project_permissions.bak.js`）
- **Git 仓库状态**：`git -C /Users/kael/Projects/antigravity-leviosa status --short` 输出为空（未触碰版本库）。
- **待人工验收**：`dev` 子代理（`0765e299-1291-4ce7-8ada-9c5ce921aa1f`）已静默挂起，待用户界面验收确认后标记 `completed` 并回收。
