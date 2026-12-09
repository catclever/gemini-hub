---
id: book_card_frontend_omnibar_and_body_172
title: 实现读书笔记卡片前端联动典籍栏 (:book) 与藏书票双态渲染组件
status: in_review
priority: high
tags:
- book
- frontend
- omnibar
- ui
session: conversation://e366518e-150e-48a5-8655-38fbc0ac5057
---

# 实现读书笔记卡片前端联动典籍栏 (:book) 与藏书票双态渲染组件

## 任务目标与背景
实现读书笔记卡片 (:book) 前端书名作者联动栏与藏书票双态渲染组件：
1. 类型与注册表 (src/types/card.ts, src/lib/cardRegistry.ts, src/lib/cardType.ts, src/components/cards/cardRegistry.ts)：扩充 CardType = 'book' 及 bookTitle / bookAuthor 字段，在冒号卡片类型选择器注册 :book（📖 读书笔记）。
2. 纯逻辑引擎 (src/lib/bookScroll.ts & bookScroll.test.ts)：实现历史书籍（书名+作者关联对）去重聚合、Markdown `> 引文块` 与个人批注段落分离解析、以及同书笔记正序聚合纯函数。
3. OmniBar 书名作者联动栏 (src/components/omnibar/BookMetaBar.svelte & OmniBar.svelte)：输入 :book 展开信笺模式，顶部仅展示「📖 书名」与「✍️ 作者」两个字段，支持下拉选择历史录入过的书籍并自动联动填充作者，默认记忆最近一次在读的书。
4. 藏书票双态卡片组件 (src/components/cards/BookCardBody.svelte, App.svelte, src/lib/cardCapture.ts)：散落态 (200x190) 呈现温润米白藏书票风格（双引号水印 + `>` 原文引文 + 批注预览 + 底部《书名》· 作者落款）；聚焦态 (420x420) 呈现精美原文引文框与个人批注，顶部支持查看同书共 N 篇笔记及切换书籍，并与原生 `@` 连续吐槽主题线无缝兼容。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：PVE 节点执行 `node --test src/lib/bookScroll.test.ts`、`src/lib/cardRegistry.test.ts`、`src/lib/cardType.test.ts` 与 `npm run build`，全部测试与构建 0 报错通过。
- **交付追踪**：PVE `/root/Projects/Finnegan` 与本地工作区已通过 Mutagen 实时双向同步落盘（`src/types/card.ts`, `src/lib/bookScroll.ts`, `src/lib/bookScroll.test.ts`, `src/components/omnibar/BookMetaBar.svelte`, `src/components/cards/BookCardBody.svelte`, `src/components/OmniBar.svelte`, `src/App.svelte`）。
