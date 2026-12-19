---
id: collection_hidden_divider_label_count_131
title: 收藏夹底部隐藏分割线文案调整为 Hidden (N)
status: completed
priority: low
tags:
- collections
- ux
session: conversation://0c71208d-30ee-42a4-a845-b12e787a22ed
---

# 收藏夹底部隐藏分割线文案调整为 Hidden (N)

## 任务目标与背景
将收藏夹底部隐藏分组分割线提示文字由 `hidden` 调整为 `Hidden (N)`（保留顶部书签角标与数量胶囊不计入隐藏项的逻辑）。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`node --check web/collection_panel.js` 与 `test_hidden_favorites_130.mjs`（`ALL_TASK_130_TESTS_PASSED`）通过；CDP 热重载实机往返验证确认收起与展开状态下分割线文案均稳定显示 `Hidden (N)`。
- **交付轨迹**：已同步至 `antigravity-leviosa`，Commit `a59e2fb`（`main -> origin/main`：`6a0bac9..a59e2fb`）。
