---
id: fix_pinned_multi_workspace_project_dots_162
title: 修复 Pinned 多工作区/别名项目缺少颜色提示灯的问题
status: completed
priority: medium
tags:
- pinned
- dots
- theme
- worker
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 修复 Pinned 多工作区/别名项目缺少颜色提示灯的问题

## 任务目标与背景
修复多工作区或别名项目（如 `antigravity-leviosa,com.google.antigravity`、`magician,invoker`）在 Pinned / 运行中收藏会话上缺少项目颜色提示灯的问题：
1. `worker/antigravity_theme_sync.js`：新增 `safeDecodeParam` 安全 URL 解码 `query.project`，解决 TaiChi 传入 `%2C` / `%2F` 时 `project.split(',')` 无法拆分多候选名导致查色失败的问题；
2. `web/api.js`：`fetchThemeColor` 对逗号分隔的多候选项目逐个查询（复用单项目已有缓存与结果，同时规避 TaiChi 网关对旧 `%2C` URL 的 24h 负缓存）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check` 全部通过；Node 直测 `antigravity_theme_sync.js` 对 `antigravity-leviosa%2Ccom.google.antigravity` 正确解码并返回 `#4c9a2a`；CDP 热重载实机校验 12/12 `Pinned` 会话（`totalPinned: 12, missingCount: 0`），原缺失的 `9530db00`、`d77655af`、`d4d8265a` 均恢复准确颜色提示灯。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `43595fd`（`main -> origin/main`）。
