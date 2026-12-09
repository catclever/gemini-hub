---
id: fix_agent_survival_tools_and_send_message_handoff_007
title: 修复 Dalembert::Agent 生存工具丢失、Profile 兜底与 SweBenchWorkflow send_message 解包
status: completed
priority: high
tags:
- bugfix
- agent
- swe-bench
- send_message
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 修复 Dalembert::Agent 生存工具丢失、Profile 兜底与 SweBenchWorkflow send_message 解包

## 任务目标与背景
Fix three runtime defects uncovered by the live Railway WSS smoke probe: (1) prevent Dalembert::Agent#initialize from overwriting @tools and stripping Descartes default survival tools (send_message, write_working_note, inner_thought); (2) bypass RubyLLM::Profile.load when base_url/api_key are resolved and support zero-config fallback in ProfileResolver for unknown profiles like 'workbuddy' when LLM_BASE_URL is active; (3) unwrap Descartes::Tool::SendMessage context values in SweBenchWorkflow so stage reports are preserved across stages. Verify with bundle exec rspec and live Railway smoke probe.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`bundle exec rspec` 全量单测通过 -> `100 examples, 0 failures`（0.05042s），新增/更新断言验证 `Dalembert::Agent` 在 `@tools` 中保留 `send_message` 等生存工具、`ProfileResolver` 支持未知显式 profile（如 `workbuddy`）回退 12-Factor `LLM_BASE_URL` + `LLM_API_KEY`、以及 `SweBenchWorkflow` 解包 `send_message` 真实报告值。
- **交付与环境流向**：
  - Commit SHA: `e368025` (`fix: preserve descartes survival tools in agent and unwrap send_message stage reports`, 7 files changed, 151 insertions, 15 deletions)
  - 远端推送：`https://github.com/catclever/Dalembert.git` `070f6cf..e368025 main -> main`
