---
id: webkit_selection_quote_and_finnegan_010
title: WebKit 划词桥接：金句卡片生成与 Finnegan 意识流直投（Kavita Deep-link）
status: backlog
priority: medium
tags:
- mac
- webkit
- quote-card
- finnegan
session: null
---

### 目标
在 Kavita `WKWebView` 中注入松耦合的划词桥接层，把此前设计的“选区浮动胶囊 -> 精美金句卡片生成器 + Finnegan 意识流直投”能力无损迁移到新架构。

### 前置依赖
- `mac_kavita_webkit_shell`

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- **松耦合注入原则**：仅依赖标准 `window.getSelection()`、`location.href` 及 Kavita 官方 REST API，不耦合 Kavita 内部 Angular DOM，确保 Kavita 升级不破坏外挂。
- 通过 `WKScriptMessageHandler` 将选区文本、当前页面 URL（作为 Kavita Web Deep-link）与当前书籍元数据回传给 Swift 原生层。
- **金句卡片生成**：复用原 `quote-image.js` 的设计审美（或在 SwiftUI / 独立本地渲染层生成高分 PNG 卡片，支持一键复制/保存）。
- **Finnegan 意识流联动**：提供划词快捷投递入口，将摘录、感想与 Kavita 网页 Deep-link 推送至 Finnegan，实现点击链接直跳原文位置（无需维护脆弱的 `aiebook://` 自定义协议）。

### 验收标准
1. 在 Kavita WebKit 壳内划词可稳定唤起自定义操作入口，准确捕获选区文本与当前页 Deep-link。
2. 成功生成并导出精美金句 PNG 卡片。
3. 成功投递一条意识流卡片至 Finnegan，且附带链接可跳回 Kavita 对应阅读位置。
