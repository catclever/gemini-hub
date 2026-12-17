---
id: mac_ai_reading_companion_sidebar_011
title: Mac 原生 SwiftUI AI 伴读侧边栏（划词/截屏多模态问答）
status: backlog
priority: medium
tags:
- mac
- swiftui
- ai
- reader
session: null
---

### 目标
在 `AiEbookApp` 的 Kavita WebKit 阅读窗口旁打造原生 SwiftUI AI 伴读侧边栏，补齐此前未完成的 AI 伴读/问答闭环。

### 前置依赖
- `mac_kavita_webkit_shell`
- `webkit_selection_quote_and_finnegan`（复用划词消息桥接）

### 关键技术要点（参考 `kb/architecture_v2_pve_kavita.md`）
- 采用 SwiftUI SplitView/右侧可收起抽屉：左侧 Kavita `WKWebView`，右侧原生 AI 聊天与划词解释面板，完全不侵入 Kavita 网页布局。
- 支持两种输入模式：
  1. **文本划词问 AI**：通过 `WKUserScript` 将选区文字 + 当前书籍/章节上下文一键送入对话。
  2. **扫描版 PDF 截屏问 AI**：支持调用 `WKWebView.takeSnapshot` 截取当前视口/选区，直接送入多模态模型解析。
- 复用/统一 `@AppStorage` API 配置（兼容 OpenAI 协议及后续 Cartridge 向量/知识库接口扩展）。

### 验收标准
1. 阅读时可一键展开/收起 AI 侧边栏，划词发送后能收到流式回答。
2. 对 PDF 页面支持一键截屏发给多模态模型提问。
3. `swift build` 通过并完成端到端交互自测。
