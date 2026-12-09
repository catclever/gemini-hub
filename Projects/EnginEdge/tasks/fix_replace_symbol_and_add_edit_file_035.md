---
id: fix_replace_symbol_and_add_edit_file_035
title: 修复 replace_symbol 限定名与缩进翻倍并新增 edit_file 精确替换工具及同步 PVE
status: completed
priority: high
tags:
- ast
- edit_file
- pve
- rust
session: f7200a00-3c54-4eac-8561-128feea69dbc
---

# 修复 replace_symbol 限定名与缩进翻倍并新增 edit_file 精确替换工具及同步 PVE

## 任务目标与背景
修复 `replace_symbol` / `read_symbol` / `get_outline` 在 `src/ast.rs` 中的限定名解析、歧义拦截、行首对齐与缩进归一化；新增 `edit_file` 精确文本块替换工具并同步至 PVE 重新编译部署。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

### 1. 质量验证（Quality Track）
- **PVE 单元测试全量通过**：在 `Antigravity:/root/Projects/EnginEdge` 执行 `/root/.cargo/bin/cargo test`，**60 passed, 0 failed**（含新增 `ast::tests::test_python_qualified_symbol_disambiguation`、`ast::tests::test_python_replace_symbol_indentation_no_doubling`、`tools::tests::test_edit_file_tool_execution` 及更新后的 `test_read_symbol` / `test_tools_preset_full` / `test_tools_preset_light`）。
- **PVE Release 构建**：执行 `/root/.cargo/bin/cargo build --release` 成功（15.39s）。
- **MCP 冒烟测试**：向 `/root/Projects/EnginEdge/target/release/enginedge mcp` 发送 `initialize` + `tools/list`，确认返回 `exposed tools: 18`，包含 `edit_file` 与支持限定名/缩进说明的 `replace_symbol`。

### 2. 交付追踪（Delivery Track）
- **本地代码改动**：`src/ast.rs`、`src/tools.rs`、`src/server.rs`、`src/main.rs`、`src/bench.rs`。
- **PVE 同步与二进制更新**：通过 `mutagen sync flush EnginEdge` 同步至 `Antigravity:/root/Projects/EnginEdge`，并将最新 Release 二进制原子替换至 `/root/.cargo/bin/enginedge`（与 `target/release/enginedge` 的 SHA-256 均为 `1ee62912bd3d87c07c61a9362503b67ad0e563bf2b4e1196d5dac111593ead69`）。
