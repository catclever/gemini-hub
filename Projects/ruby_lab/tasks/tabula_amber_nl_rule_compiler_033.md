---
id: tabula_amber_nl_rule_compiler_033
title: 实现自然语言到 Amber 1.0 规则编译器 (NL2Amber)
status: completed
priority: medium
tags:
- tabula_amber
- amber
- llm
- compiler
session: conversation://d3fda150-e949-408b-82c9-fda29bb7e70a
---

# 实现自然语言到 Amber 1.0 规则编译器 (NL2Amber)

## 任务目标与背景
在 `ruby_lab/tabula_amber` 中构建「自然语言规则 + BGG 机制标签 -> Game IR -> Amber 1.0 DSL」编译器流水线：
- 严格遵循 `ruby-llm-usage` 规范：使用 `RubyLLM::LLMService.new(profile_name: ...)` 调用模型，用 `LLMJSON.parse(response.content)` 容错解析（严禁虚构 `LLMJSON::Model`）。
- Stage 1：根据 BGG `boardgamemechanic` 标签挂载基础机制提示，将自然语言规则书编译为强约束 Game IR JSON（状态字段、回合阶段、动作定义、优先级覆盖规则、胜利条件）。
- Stage 2：将 Game IR 生成为标准 Amber 1.0 `Amber::Rules.register` 代码，并在独立验证流程中执行 `Amber.check!` 环检测、静态语法校验与 DOT 图谱导出（校验失败自动回传错误自愈重试）。
- 提供 `bin/compile_rules` CLI 与全套离线 Stub 单测。
- 依赖前置任务：`tabula_amber_scaffold_and_bgg_harvester`。参考知识库：`kb/amber_framework.md`。

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量与功能验证**（复用 PVE 远程 `dev` 代理实测结果）：
  - `cd /root/Projects/ruby_lab/tabula_amber && mise exec -- bundle exec ruby -Itest -Ilib test/nl_compiler_test.rb` → **15 runs, 222 assertions, 0 failures, 0 errors, 0 skips** (exit code 0)。
  - 覆盖 BGG 机制模板路由、Game IR Schema 校验、Amber 1.0 DSL 生成、静态语法与安全检查（无 `Process.fork`/`RLIMIT_AS` 反模式）、`Amber.check!` 环检测 + DOT 导出、自愈重试以及 `bin/compile_rules` CLI 执行。
- **交付与同步**：Mutagen (`ruby-lab`) 已双向同步全部编译器源码、CLI 与单测至 Mac 本地 `/Users/kael/workbench/ruby_lab/tabula_amber`。
