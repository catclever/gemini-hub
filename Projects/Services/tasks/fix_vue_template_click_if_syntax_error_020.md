---
id: fix_vue_template_click_if_syntax_error_020
title: Fix Vue @click inline if statement syntax error in integrity modal
status: completed
priority: high
tags:
- bugfix
- frontend
- vue
session: conversation://7df04cd0-5a45-463f-9d23-9f5f623bff7c
---

## 背景与问题
Task 019 合并后的 `static/index.html` 第 1151、1156 行在弹窗按钮 `@click` 中使用了 `if (confirmDelete(...)) showIntegrityModal = false` 与 `if (confirmRedownload(...)) showIntegrityModal = false` 语句，Vue 3 模板编译器抛出 `Error parsing JavaScript expression: avoid using JavaScript keyword as property name: "if"` 与 `Uncaught SyntaxError: Unexpected token 'if'`。

## 修复内容
- 将 `/Users/kael/Library/Services/hf-model-manager/static/index.html` 第 1151、1156 行的 `@click` 语句改为标准短路逻辑表达式：
  - `confirmDelete('delete_local', integrityVariant.folder_name) && (showIntegrityModal = false)`
  - `confirmRedownload(integrityVariant.folder_name) && (showIntegrityModal = false)`
- 扫描全文件确认其余 `@...` 事件处理器中不再包含 `if`/`for`/`while`/`switch`/`return`/`let`/`const`/`var` 语句。

## 验证结论
- `node --check` 校验 `<script>` 语法通过，正则表达式扫描 `static/index.html` 确认无剩余语句型事件绑定，输出 `VUE_TEMPLATE_AND_JS_OK`（exit `0`）。
