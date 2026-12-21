---
id: upgrade_permission_prompt_ui_138
title: 升级单选确认框适配 Antigravity 2.42.0 双架构 UI
status: in_review
priority: high
tags:
- ui
- permissions
- bugfix
session: conversation://2d74c2f5-737c-4f7d-bcc7-5cbc5f61dd5b
---

# 升级单选确认框适配 Antigravity 2.42.0 双架构 UI

## 任务目标与背景
适配 Antigravity 2.42.0 新版两套权限确认框 UI（M3d/K3d ask_permission 单选框与 inline-permission-card），修复 double_click_submit.js 防误触与重复提交、补全 project_permissions.js 全部 21 条 chrome.i18n 模板与 nested strong 隐藏/inline 卡片盾牌支持、修复 background.js 全局 textarea 样式误伤透明叠加编辑器，并顺便核查主窗口下此前样式/盾牌未生效的具体根因。严禁触碰工作区中无关未提交改动（web/file_editor.js、worker/antigravity_file_api.js、worker/antigravity_kitty_api.js）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论（双轨验收）
### 1. 质量验证（复用 `dev` 沙箱单次校验结果）
- `node --check` 语法校验：
  - `SYNTAX OK: double_click_submit_task_138.js`
  - `SYNTAX OK: project_permissions_task_138.js`
  - `SYNTAX OK: background_task_138.js`
- `node /Users/kael/.gemini/antigravity/brain/744d9bd0-dbbd-4b4b-b8b8-0cfcedd7f3ab/scratch/verify_task_138.mjs`：
  - `PASS: simplifyPermissionOptionLabel (31/31 cases, all 21 templates + multi-line SSH + negative cases)`
  - `PASS: project_permissions_task_138.js static invariants`（`observer.disconnect()` 仅存于 cleanup；`maintainInlinePermissionCards` 0 处 `textContent=` 写入）
  - `PASS: double_click_submit_task_138.js static invariants`（`WeakMap` 取代 DOM `data-was-checked`；严格排除麦克风/输入框/嵌套 button；`e.detail === 1` 防重复提交）
  - `PASS: background_task_138.js static invariants`（豁免 `permission-target-editor` 与 `ask-question-writein`，收紧 `div.cursor-pointer.bg-secondary`）
### 2. 交付痕迹
- 已在 TaiChi 运行目录 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/` 完成备份与覆盖合并：
  - `double_click_submit.js`（9113B，备份 `double_click_submit.bak.js` 5024B，`cmp -s` 一致）
  - `project_permissions.js`（280722B，备份 `project_permissions.bak.js` 252553B，`cmp -s` 一致）
  - `background.js`（166098B，备份 `background.bak.js` 165069B，`cmp -s` 一致）
- 三个 `_task_138.js` 草稿均已清理；Git 仓库 `/Users/kael/Projects/antigravity-leviosa` 暂未同步（待主窗口人工实测验收后再同步与提交）。
- 遗留：`dev` 子代理（`744d9bd0-dbbd-4b4b-b8b8-0cfcedd7f3ab`）保持挂起待验；待公主下次遇到权限确认框实测确认无误后标记 `completed` 并同步 Git。
