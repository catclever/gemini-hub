---
id: yusi_lightweight_slip_redesign_255
title: 轻量化重构「语丝」(line) 双态诗签与书签条视觉
status: completed
priority: medium
tags:
- yusi
- frontend
- ui
- design
session: conversation://e86df2fd-e7e9-4b33-a667-141ea918422f
---

# 轻量化重构「语丝」(line) 双态诗签与书签条视觉

## 变更概述
将「语丝」(type: line) 双态卡片全面轻量化为「宣纸诗签 / 银边书签条」美学：
1. UICard.svelte：
   - 散落态：宽 196px、高度自适应 92~138px、圆角 10px、微透磨砂纸感与轻柔阴影（告别 200×190 厚方砖）。
   - 聚焦态：宽 396px、高度自适应 176~320px、圆角 16px、半透轻笺感与轻盈浮影（告别 420×420 厚重弹窗模态）。
2. LineCardBody.svelte：
   - 散落态：1px 淡银丝左缘 + 极淡 YusiIcon，默认隐藏时间与 #标签（悬停/前景/光环时浮现）。
   - 聚焦态：移除上下硬分割线、装饰短线与虚线方框；顶部极淡一行出处；同源语丝改为无框单行文字链；底部操作改为无框幽灵文字按钮「复制」与「原境 ↗」。

## 验证结论
- [x] 核心逻辑已实现并通过验证

## 验证结论
- 质量与功能验证：`cd frontend && npm run build && npm test` 退出码 `0`（Vite 生产构建 145 modules / 42 Svelte files 通过；`node --test src/lib/*.test.ts` `419 / 419 passed, 114 suites, 0 failed`）。
- 交付范围：`UICard.svelte`、`LineCardBody.svelte`。
