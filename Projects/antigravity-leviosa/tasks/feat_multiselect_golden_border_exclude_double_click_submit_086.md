---
id: feat_multiselect_golden_border_exclude_double_click_submit_086
title: 支持多选组件选项选中金色边框高亮并严格排除双击提交
status: completed
priority: medium
tags:
- ui
- multiselect
- styling
- interaction
session: 445f655c-a1d4-4633-b042-b357c764096b
---

## 需求描述
为多选组件（`input[type="checkbox"]`）选项增加与单选一致的选中金色边框（`#FFD700`）及微光阴影（`0 0 8px rgba(255, 215, 0, 0.3)`），并使序号方块亮起黑体高亮，同时严格限制并排除双击提交行为，确保多选场景下反复勾选/取消勾选不误触提交。

## 改动内容
1. `web/double_click_submit.js`：
   - 样式层：选择器扩展支持 `label:has(input[type="checkbox"]:checked)`，以及对数字小方块（`.bg-border` / `[data-testid*="shortcut-badge"]`）的金色背景和黑色加粗字形联动；
   - 交互层：在 `mousedown` 与 `click` 事件中加入对 `label.querySelector('input[type="checkbox"]')` 的严格守卫，遇多选组件立即返回并清除标记，绝不记录 `data-was-checked`，彻底避免多选点击误触表单提交；
   - 兼容层：提交按钮寻找逻辑兼容现代 Antigravity 的 `[data-testid="interaction-continue-button"]` 与包含 Submit / Continue 文本的主确认按钮。
2. 同步更新工作区 `Projects/antigravity-leviosa` 与运行区 `com.google.antigravity`。

## 验证结论
- **质量验证**：
  - 执行 `node -c Projects/antigravity-leviosa/web/double_click_submit.js` 与 `node -c Library/Services/taichi/apps/com.google.antigravity/web/double_click_submit.js` 语法编译无误（Exit code 0）；
  - 代码逻辑检查：复选框勾选通过 `:has(input[type="checkbox"]:checked)` 触发 `#FFD700` 边框与微光；点击/按下事件中一旦检测到 `input[type="checkbox"]` 立即中断事件处理，严格阻止自动提交触发。
- **交付追踪**：
  - 代码已同步至 `/Users/kael/Projects/antigravity-leviosa/web/double_click_submit.js` 与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/double_click_submit.js`。
