---
id: kitigravity_selection_and_codeblock_ui_076
title: KitiGravity 划词浮层与代码块快捷投递前端交互
status: completed
completed_at: 2026-12-07T02:56:33.184Z
priority: high
tags:
- feature
- kitty
- ui-injection
session: conversation://c2436b92-83b1-4b49-8de3-f39258ed44fd
---

# KitiGravity 划词浮层与代码块快捷投递前端交互

## 任务目标与背景
实现 KitiGravity 前端划词发送与代码块一键投递交互模块（web/kitty_companion.js、web/api.js、web/file_editor.js、web/main.js）：
1. 划词浮层注入：严格限定在 [data-testid="conversation-view"] 对话区域内，在原生 selection-quote-button 浮动条旁注入「🐱 Kitty」按钮，采用 mousedown 阶段立即触发防选区塌缩，并与 file_editor.js 的 Edit 按钮共享协同父容器样式（消除互斥重置）。
2. 代码块快捷投递：针对对话区内 AI 输出的 Shell/命令行代码块（提取 .code-line .line-content 拼装纯净多行代码），在代码块头部工具栏（Copy code 旁）注入原生质感的 Kitty 投递图标按钮。
3. 执行交互与多目录选择：默认左键点击为「安全上膛不回车」（粘贴至伴生 Kitty 并聚焦），按住 ⌥ Option 点击为「直接回车执行」；多目录工作区若尚未记录偏好目录（收到后端 MULTI_DIR 响应），弹出挂载于 document.body 的 position: fixed 轻量子目录选择浮层并写入 ag_kitty_dir_pref_v1。
参考知识库：kb/dom-manipulation.md, kb/graveyard/kb-trigger-silent-crash-and-clipping.md, kb/graveyard/dom_injection_loose_regex_and_scope_bleeding.md

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 研发自测与验证记录
- **自测脚本与命令**：`node --experimental-vm-modules verify_kitigravity_076.mjs` & `node --check`
- **实测指标**：`15/15 checks passed, 0 SyntaxErrors, 0 ReferenceErrors`（覆盖 V8 `SourceTextModule` 严格模式加载、单包与 `>4000` 字符分块 UTF-8 Base64 传输、`.code-line .line-content` 多行纯净提取与非 Shell 语言过滤、`#ag-selection-kitty-btn` 与 `#ag-selection-editor-btn` 动态偏移共处及还原、`conversation-view` 严格作用域守卫、`MULTI_DIR` `position: fixed` 目录选择器挂载与记忆重试）。
