---
id: centralize_services_json_registry_150
title: 中心化重构 services.json 为全局单文件注册表
status: completed
priority: high
tags:
- envctl
- centralize
- ui
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 中心化重构 services.json 为全局单文件注册表

## 任务目标与背景
将分散在各项目目录的 `services.json` 收口为唯一中心化注册表 `~/.gemini/Projects/services.json`：更新 `envctl.py`（含向后迁移与 `(project, id)` 联合键控）、`env_mcp_server.py`、`dev-server/SKILL.md`、`worker/service_manager_api.js`（`open_config` 免传 `project`）及 `web/env_panel.js`（`#lep-config-btn` 始终可用）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
1. **质量与功能验证**：
   - `python3 .../scratch/test_envctl.py -v`：`7 passed, 0 failed`（含分片 `services.json` 自动合并迁移与删除旧文件测试）。
   - `uv run --offline --with mcp python3 .../scratch/test_env_mcp_server.py -v`：`2 passed, 0 failed`。
   - `node --check worker/service_manager_api.js && node --check web/env_panel.js` 退出码 `0`。
   - 实机迁移与接口校验：`envctl.py config-path --init --json` 成功将 `zoetrope/services.json` 合并入 `/Users/kael/.gemini/Projects/services.json` 并清理旧分片文件；`curl .../worker/service_manager_api?action=open_config&noOpen=1&nocache=1` 返回中心路径；CDP 热重载后 `#lep-config-btn` 始终可见可用。
2. **交付与环境流向**：
   - 已部署 `~/.gemini/config/scripts/envctl.py`、`~/.gemini/config/scripts/env_mcp_server.py`、`~/.gemini/config/plugins/dev-team/skills/dev-server/SKILL.md`，并更新 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/worker/service_manager_api.js` 与 `web/env_panel.js`。
