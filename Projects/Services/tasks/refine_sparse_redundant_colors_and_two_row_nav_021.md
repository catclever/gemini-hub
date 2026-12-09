---
id: refine_sparse_redundant_colors_and_two_row_nav_021
title: Refine sparse/redundant colors, icon-only row actions, and two-row header nav
status: completed
priority: medium
tags:
- ui
- frontend
- polish
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与诉求
根据用户验证反馈，对 `/Users/kael/Library/Services/hf-model-manager/static/index.html` 的色彩语义、列表快捷操作及顶部导航布局做以下调整：
1. 未完整落盘（`model_sparse`）改回红色系（`red`），冗余副本（`has_redundant` / `清理冗余副本`）改为紫色系（`purple`），消除冗余提示中的蓝紫色；
2. 列表行中的未落盘快速操作改为仅灰色图标按钮（行内保留 MAC 侧删除与灰色刷新图标用于重下），打开诊断弹窗后展示完整文字按钮；弹窗及进度条中的“重新下载”改为蓝色（`blue`）；
3. 顶部导航栏拆分为两行：第一行放置 4 个分类 Tab，第二行放置本地过滤搜索框、排序下拉及在线搜索/刷新按钮；
4. `AI_ZOO / ModelScope` Tab 标签去除 `AI_ZOO / ` 前缀，改为 `ModelScope`。

## 验证结论
- `node --check` 校验 `<script>` 块与正则表达式检查 Vue 事件处理器通过，输出 `UI_POLISH_VALIDATED_OK`（exit `0`）。
