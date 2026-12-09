---
id: hub_session_swe_bench_routing_and_budget_005
title: 打通 WebSocket Session 三阶段状态机路由、写工具掩码补全与分段轮数结转
status: completed
priority: high
tags:
- swe-bench
- hub-session
- workflow
- rspec
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# 打通 WebSocket Session 三阶段状态机路由、写工具掩码补全与分段轮数结转

## 任务目标与背景
Implement Dalembert::HubExtension::SessionPatch (prepended onto Descartes::Hub::Session), update SweBenchWorkflow::WRITE_LOCAL_PATTERN to include append_ and manage_imports, implement Option A segmented turn quota + unused-turn rollover with default max_turns = 45 and graceful sub-stage turn-cap handoff, update ProfileResolver 12-factor ENV['LLM_API_KEY'] precedence for zero-config Railway/hy4 deployments, protect benchmark artifacts in .gitignore/.dockerignore, and verify with RSpec (hub_session_swe_bench_spec.rb, swe_bench_workflow_spec.rb, profile_resolver_spec.rb). Reference: ~/.gemini/Projects/Dalembert/kb/swe_bench_and_tool_masking_architecture.md.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论
- **质量验证**：`bundle exec rspec` 全量单测通过 -> `98 examples, 0 failures`（0.0514s），覆盖 `Dalembert::HubExtension::SessionPatch`（13 个 EnginEdge 工具 6 -> 7 -> 11 分阶段屏蔽、`ping`/`echo` 及全部 5 个云端工具物理剔除、`phase_change` 流式事件、`handle_execute_tool` 防绕过拦截）、`SweBenchWorkflow`（`append_file` / `manage_imports` 掩码、`DEFAULT_MAX_TURNS = 45`、分段配额与未用轮数结转、超轮自动交接与异常熔断）及 `ProfileResolver`（12-Factor `LLM_BASE_URL` + `LLM_API_KEY` 优先级）。
- **交付与环境流向**：
  - Commit SHA: `070f6cf` (`feat: wire hub session to 3-stage swe-bench workflow with write-tool masking and turn rollover`, 10 files changed, 1384 insertions, 93 deletions)
  - 远端推送：`https://github.com/catclever/Dalembert.git` `bdf685b..070f6cf main -> main`（触发 Railway 自动构建部署）
