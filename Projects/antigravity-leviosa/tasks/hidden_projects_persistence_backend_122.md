---
id: hidden_projects_persistence_backend_122
title: 扩展对话收藏存储后端以持久化侧边栏隐藏项目列表
status: completed
priority: high
tags:
- backend
- collections
- sidebar
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 扩展对话收藏存储后端以持久化侧边栏隐藏项目列表

## 任务目标与背景
扩展 `worker/conversation_collections_api.js`，支持在 `~/.gemini/antigravity/conversation_collections.json` 中原子持久化隐藏项目列表 `hiddenProjects: string[]`。

### 核心要求
1. 规范化扩展 Schema：`{ version: 1, updatedAt, favorites, pinnedSnapshot, hiddenProjects: [] }`（`hiddenProjects` 字符串去空白、严格去重、保序）。
2. 确保现有 `add`、`remove`、`sync_pinned`、`save`（若 payload 未显式传 `hiddenProjects` 则保留原值）不会意外清空 `hiddenProjects`。
3. 新增 Action：
   - `toggle_hidden_project`：接收 `project`（或 `payload_b64` 中的 `project` / `hidden`），若显式传 `hidden`（`true`/`false`/`1`/`0`）则按指定态更新，否则取反切换；原子写盘并返回 `{ success: true, project, hidden, hiddenProjects, collections, updatedAt }`。
   - `get` 与 `save` 响应中统一透传 `hiddenProjects`（位于 `collections.hiddenProjects`）。
4. 编写隔离 Node 单测验证 `hiddenProjects` 读写、跨操作保留与 `toggle_hidden_project` 幂等/取反逻辑。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 同步交付轨迹
- 已合并运行验证并随 `#121`–`#125` 统一同步提交至 `antigravity-leviosa` `main`（Commit `1863e27`，已推送 `origin/main`：`731203d..1863e27`）。
