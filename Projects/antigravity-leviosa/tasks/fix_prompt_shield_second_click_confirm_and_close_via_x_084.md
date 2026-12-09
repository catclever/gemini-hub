---
id: fix_prompt_shield_second_click_confirm_and_close_via_x_084
title: 项目权限确认框盾牌支持第二次点击确认提交且仅点击✕收起
status: completed
priority: medium
tags:
- permissions
- ux
- bugfix
session: 86690a80-ace4-4152-8cb5-e2484f01d735
---

# 项目权限确认框盾牌支持第二次点击确认提交且仅点击✕收起

## 变更概述
针对权限确认框（`ask_permission` / `MWc`）中的伸缩盾牌按钮优化二次点击与收起逻辑：
1. **二次点击即确认**：当盾牌已展开为金色胶囊（`data-active="true"`）时，再次点击胶囊本体或左侧折叠数字标号，不再误触收起，而是直接寻找并触发 `Submit`（`interaction-continue-button`）完成确认提交（与全局双击提交体验对齐）；
2. **专属收起入口**：严格限定仅点击胶囊右侧的 `✕`（`[data-action="deactivate-shield"]`）时才执行收起并恢复仅本会话授权；
3. **视觉细节强化**：`✕` 增加微圆角与 hover 高亮反馈（`rgba(245, 158, 11, 0.35)`），提示文案更新为「已启用项目授权：再次点击直接确认提交（点击右侧 ✕ 取消）」。

## 验证结论
1. **质量验证**：
   - 语法检查：`node --check web/project_permissions.js` 退出码 `0`；
   - 运行时实测：通过 `debug_probe.js` 连接运行实例 `[CDP:9222]` 热重载 `project_permissions.js`，`initProjectPermissions()` 成功重新挂载，DOM 事件绑定正常生效。
2. **交付追溯**：
   - 运行态文件已落盘热更：`/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/project_permissions.js`；
   - 版本库 Commit: `b2632e7` (`fix: 项目权限确认框盾牌支持二次点击确认提交且仅点击 ✕ 收起`)；
   - 远端推送：已推送到 GitHub `main -> main`。
