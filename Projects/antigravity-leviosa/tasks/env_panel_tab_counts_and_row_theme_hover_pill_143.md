---
id: env_panel_tab_counts_and_row_theme_hover_pill_143
title: 提示灯迁至Tab数字、外图标仅红灯显现及整行主题边框悬停胶囊
status: completed
priority: medium
tags:
- ui
- polish
- leviosa
session: conversation://41f5e0d6-5517-4fcd-8131-f43c09c8fa8b
---

# 提示灯迁至Tab数字、外图标仅红灯显现及整行主题边框悬停胶囊

## 变更概述
移除标题旁 `#lep-title-dot`，改为在「当前 / 全部」Tab 上展示数字提示灯（有错误/不可达优先显示红灯数字，否则显示绿灯运行数）；最外部 `#leviosa-env-badge` 仅在存在红色异常时展示，无异常完全隐藏；项目主题色边框与淡色底色应用到整个 `.lep-row` 条目，项目名胶囊默认隐藏改为悬停条目时显现。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
1. **质量与功能验证**：
   - `node --check web/env_panel.js` 退出码 `0`。
   - CDP 热重载实测：`titleDotExists: false`；`outerBadgeDisplay: "none"`（无红错完全隐藏）；`allTabText: "1"` (`is-running`)；`curTabText: ""`；整行 `.lep-row` 已命中 `psy_garden` 主题色 `rgb(125, 90, 80)` 边框与淡底；项目胶囊常态 `display: none`、悬停条目显现。
2. **交付与环境流向**：
   - 已直接修改实装文件 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/env_panel.js`（未修改 Git 仓库）。
