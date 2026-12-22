---
id: register_stage_preview_env_service_042
title: 注册 Zoetrope 舞台预览服务到 env-manager MCP
status: completed
priority: low
tags:
- env-manager
- config
session: conversation://f96a92f2-a0d5-43f3-b2bd-c6787ee8856b
---

# 注册 Zoetrope 舞台预览服务到 env-manager MCP

## 变更概述
将 Zoetrope 本地舞台预览服务注册到 `env-manager` MCP（持久化于 `/Users/kael/.gemini/Projects/zoetrope/services.json`）。

- Service ID: `stage`
- Name: `舞台预览`
- Target: `local`
- Cmd: `.venv/bin/python server.py --host 127.0.0.1 --port 18090`
- URL: `http://127.0.0.1:18090/`
- Session: `[zoetrope] env-stage`

## 验证结论
- `env_register` 返回 `success: true`，配置文件写入 `/Users/kael/.gemini/Projects/zoetrope/services.json`。
- `env_list(project="zoetrope")` 回读确认服务 `stage` 已注册，当前状态 `stopped`（遵循按需启动原则，未自动拉起）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
