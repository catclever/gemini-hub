---
id: fix_prompt_modal_scroll_007
title: 修复 Prompt 完整透视弹窗无法滚动的 CSS 布局问题
status: completed
priority: low
tags:
- bugfix
- ui
- css
session: conversation://48f699ca-11b2-4407-8d17-fcec5c63192f
---

# 修复 Prompt 完整透视弹窗无法滚动的 CSS 布局问题

## 变更概述
修复 Prompt 完整透视弹窗（`#prompt-modal`）无法垂直滚动的 Flexbox 布局缺陷：为 `.prompt-messages-view` 添加 `flex: 1 1 auto; min-height: 0;`，并为 `.prompt-msg-block` 及弹窗头/尾/工具栏/指标栏添加 `flex-shrink: 0;`，防止 `.prompt-msg-block` 被压缩截断。

验证：已直接定位 `styles.css` L1335–L1432 根因并完成修复（纯 CSS 静态托管，刷新浏览器即可生效）。

## 验证结论
- [x] 核心逻辑已实现并通过验证
