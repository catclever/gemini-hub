---
id: kanban_card_show_task_number_104
title: 在任务看板卡片头部醒目展示防截断任务编号
status: completed
priority: medium
tags:
- ui
- kanban
- ux
session: 4282f618-0b6a-49c7-a16e-c9884bc4f2c4
---

## 变更概述
此前任务卡片左上角直接展示完整文件名 `t.id` 并设置右侧省略 truncation，导致末尾的任务编号（如 `_095.md`、` _100.md`）在长文件名下被完全截断隐藏。
1. 在 `web/panel_inject.js` 新增 `parseTaskNumberAndSlug()` 辅助函数，自动从 `t.id` 提取后缀或前缀数字编号及语义化 slug（如 `#095` + `fix_project_name_breadcrumb_anchor_extraction`），无编号的遗留任务保持纯 slug 展示。
2. 在卡片头部左侧胶囊中将 `#编号` 以 `shrink-0` 粗体独立置于优先级发光圆点右侧，确保无论文件名多长、列宽多窄，任务编号始终完整可见，仅对后续 slug 文本做截断省略（悬停仍展示完整文件名）。
3. 同步更新至 Taichi 运行时目录。

## 验证结论
- `node --check /Users/kael/Projects/antigravity-leviosa/web/panel_inject.js` 语法检查通过（退出码 0）。
- `node -e` 执行 `parseTaskNumberAndSlug()` 对 6 类命名样例（标准后缀编号、三位数编号 `100`、`000`、`002`、无编号历史任务、前缀编号 `001_setup.md`）全部精确解析。
- `diff -u` 验证开发仓库与 `/Users/kael/Library/Services/taichi/apps/com.google.antigravity/web/panel_inject.js` 完全一致。
