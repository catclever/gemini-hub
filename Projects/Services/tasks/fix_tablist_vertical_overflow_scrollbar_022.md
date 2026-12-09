---
id: fix_tablist_vertical_overflow_scrollbar_022
title: Fix unintended vertical scrollbar on horizontal tablist container
status: completed
priority: low
tags:
- ui
- css
- bugfix
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与原因
顶部导航 Tab 容器 `role="tablist"` 设置了 `overflow-x-auto` 且内部按钮带有 `-mb-px`，导致 CSS 将 `overflow-y` 自动推导为 `auto` 并因 1px 负外边距触发纵向滚动条（即使横向宽度充足）。

## 修复内容
- 为 `/Users/kael/Library/Services/hf-model-manager/static/index.html` 第 56 行的 `role="tablist"` 容器增加 `overflow-y-hidden`，并移除 4 个 Tab 按钮上的 `-mb-px`，确保宽度充足时不显示任何滚动条，仅在窄屏横向溢出时展示横向滚动条。

## 验证结论
- 脚本检查确认 `overflow-x-auto overflow-y-hidden` 存在且无 `-mb-px`，`node --check` 通过，输出 `TABLIST_SCROLL_FIXED_OK`（exit `0`）。
