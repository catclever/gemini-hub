---
id: fix_plugin_modal_perm_card_injection_096
title: 修复插件详情弹窗中误注入项目权限面板的问题
status: completed
priority: medium
tags:
- bugfix
- project-permissions
- ui-injection
session: 4f7afce7-fb69-43c8-a3ef-ebfcfa16f510
---

## 背景与根因
在打开插件详情弹窗（例如 Google Drive Plugin 详情弹窗）时，弹窗内存在文本为 `Skills` 的 Tab 按钮（`<button role="tab" id="plugin-detail-tab-skills">Skills</button>`）。`findSkillsSectionAnchor()` 原本无条件全页扫描文本为 `Skills` 或 `Customizations` 的叶子节点并向上查找 `.space-y-2, .space-y-6, .border`，命中了弹窗根元素 `<div role="dialog" class="agy-dialog ... border ...">`，导致 `#leviosa-project-settings-perm-wrapper` 被错误注入为弹窗的同级兄弟节点（位于 `fixed inset-0` 遮罩层内）；同时 `maintainProjectSettingsCard()` 在无合法锚点时未清理残留的 `#leviosa-project-settings-perm-wrapper`。

## 修改内容
1. 在 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js` 与 `/Users/kael/Projects/antigravity-leviosa/web/project_permissions.js` 的 `findSkillsSectionAnchor()` 中：
   - 增加 Project Settings 页面前置门控（校验 `[data-testid="workspace-customizations-view"]`、`[data-testid="delete-project-button"]` 或 Redux `settingsScreen.activeScreen` 以 `Project` 开头）。
   - 新增 `isExcludedProjectSettingsTarget(el)` 过滤掉 `[role="tablist"]`、`[role="tab"]`、插件详情面板节点以及非 Project Settings 的 `[role="dialog"]` / `.agy-dialog` / `[aria-modal="true"]` 与 `fixed inset-0` 遮罩直接子节点。
   - 优先从 `[data-testid="workspace-customizations-view"]` 查找锚点，再执行带过滤的标题扫描与 `[data-testid="delete-project-button"]` 兜底。
2. 在 `maintainProjectSettingsCard()` 中：当 `findSkillsSectionAnchor()` 返回空或无容器时，自动移除残留的 `#leviosa-project-settings-perm-wrapper`。

## 验证结论
- 质量验证：已执行 `node --check /Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js && node --check /Users/kael/Projects/antigravity-leviosa/web/project_permissions.js`，退出码 `0`（无语法错误）。
- 交付状态：已同步修改 TaiChi 运行时脚本与仓库源码脚本，重载 Antigravity 窗口后生效。
