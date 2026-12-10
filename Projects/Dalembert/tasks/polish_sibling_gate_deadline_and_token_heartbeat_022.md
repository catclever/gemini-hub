---
id: polish_sibling_gate_deadline_and_token_heartbeat_022
title: Guard Sibling Regression Gate by Soft Deadline & Emit Stage 3 Token Heartbeats
status: completed
priority: medium
tags:
- layer3
- guardrails
- telemetry
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Guard Sibling Regression Gate by Soft Deadline & Emit Stage 3 Token Heartbeats

## 任务目标与背景
Two targeted polish fixes from Duhem v1_stress_12 A/B validation: (1) guard SIBLING_REGRESSION_GATE with elapsed < @soft_deadline_secs (540s) so late patch submissions do not trigger a 12-turn follow-up into the 720s timeout; (2) emit cumulative-in-stage scope="heartbeat" [TOKEN_USAGE] every 5 Stage 3 LLM calls so timed-out runs retain full Stage 3 token telemetry.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 交付验收清单
- [x] `sibling_regression_gate_triggered?` 增加 `@soft_deadline_secs`（`540.0s`）软截止保护，避免超时前触发额外 12 轮验证
- [x] `run_stage_with_tracking` 在 `:patch_and_verify` 每 5 次 LLM 调用输出累计 `scope="heartbeat"` `[TOKEN_USAGE]` 事件
- [x] `spec/dalembert/workflows/swe_bench_workflow_spec.rb` 新增 2 组单测并通过全量 RSpec 验证

## 验证结论
- **质量验收**：`bundle exec rspec` → **`122 examples, 0 failures`**（耗时 `0.09881s`，exit code `0`）。
- **交付轨迹**：Commit `3b860f5` 已推送至 `catclever/Dalembert`（`8eedd41..3b860f5 main -> main`），触发 Railway 自动部署。
