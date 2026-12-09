---
id: implement_token_telemetry_and_runtime_guardrails_021
title: Implement Token Telemetry & Layer 3 Runtime Guardrails in Dalembert
status: completed
priority: high
tags:
- layer3
- guardrails
- telemetry
- swe-bench
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Implement Token Telemetry & Layer 3 Runtime Guardrails in Dalembert

## 任务目标与背景
**Goal**: Instrument real `token_usage` telemetry and implement Layer 3 Dynamic Runtime Guardrails inside `Dalembert` (`SweBenchWorkflow` + `Agent`) to recover near-miss regression/oscillation/stall failures (`8/15` salvageable candidates in 48-task baseline) without modifying the external `Descartes` gem.

**Can Run In Parallel With**: `Duhem` Layer 2 probes & `EnginEdge` Eval policy polish.

**Reference KB**: `kb/swe_bench_and_tool_masking_architecture.md`, `kb/duhem_evaluation_handoff.md`, `kb/modal_swe_bench_canary_sop.md`.

**Architectural Grounding**:
- `RubyLLM::Response#usage` already returns `{ prompt_tokens:, completion_tokens:, total_tokens: }` uniformly across OpenAI/Anthropic/Gemini providers.
- `Descartes::Agent::Base#execute` calls `@llm.call_with_system(system_prompt:, conversation_history:, tools:)` every turn and breaks on `send_message` (`yields_control?`). Both `system_prompt` and per-turn `tools` schema filtering can be steered cleanly inside `SweBenchWorkflow#run_stage_with_tracking`'s `@llm` wrapper, while `send_message` gating can re-enter a bounded Stage 3 verification pass from `SweBenchWorkflow#execute`.

**Implementation Requirements**:
1. **`token_usage` Telemetry (`Agent` / `SweBenchWorkflow` / `HubExtension`)**:
   - Capture `response.usage` (`prompt_tokens`, `completion_tokens`, `total_tokens`) on every `call_with_system` call (safe nil/missing-method guard for stub LLMs).
   - Emit `:token_usage` events (`1-arg` `EventEmitter` contract) and emit a single parseable `[TOKEN_USAGE] {"stage":...,"prompt_tokens":...,"completion_tokens":...,"total_tokens":...,"llm_calls":...}` summary line via `:thought` at stage/workflow completion so headless `EnginEdge` stderr captures exact token metrics automatically.
2. **Configurable Runtime Guardrails (`guardrails: true` default, toggleable via `ENV["DALEMBERT_GUARDRAILS"]` or init/workflow kwargs for A/B experiments)**:
   - **Anti-Oscillation Step-Back**: Track write-tool edits (`edit_file`, `write_file`, `replace_symbol`, `append_file`, etc.) by normalized file path; when the same file has `>= 4` edits in Stage 3 without success, temporarily mask write tools out of `tools` passed to `call_with_system` for 1 turn and inject `[RUNTIME GUARDRAIL: EDIT_THRASH_STEPBACK]` into `system_prompt` requiring `git diff` + root-cause diagnosis before editing again.
   - **Sibling Regression Gate on `patch_report`**: Before accepting Stage 3 `send_message(key: "patch_report")`, check Stage 3 `tool_call_start`/`tool_call_end` trace after the last edit. If edits touched source files without running a repo test command (`pytest` / `runtests.py` / `manage.py test` / `bin/test`, not just ad-hoc `python -c`) and remaining Stage 3 budget `>= 8` turns, run one bounded follow-up pass (`<= [rem_budget, 12].min` turns) instructing the agent to verify related module tests and resubmit `patch_report`.
   - **Zero-Edit Watchdog & Policy/Archaeology Circuit Breaker**: Inject dynamic `system_prompt` steering if Stage 3 reaches `>= 12` turns with `0` edits, or hits `>= 2` consecutive/total policy/git-archaeology rejections (`Error: Security policy rejected` / blocked git subcommands).
   - **Soft-Deadline Convergence Nudge**: When Stage 3 elapsed time >= soft threshold (e.g. `540s` or remaining turns `<= 15`) with at least 1 edit, inject convergence instruction to clean temporary debug scripts, verify `git status`/`git diff`, and submit `patch_report`.
3. **Verification & Deployment**:
   - Preserve 1-arg `EventEmitter` blocks (`do |data|`), `cloud_tools: []` per-stage instantiation, `Descartes::Tool::Base.tool_name`, and 2-arg `agent.execute` spec stubs.
   - Add thorough RSpec specs in `spec/dalembert/workflows/swe_bench_workflow_spec.rb` (and `hub_session_swe_bench_spec.rb`), verify `bundle exec rspec` passes 100%, update `kb/`, push to `catclever/Dalembert`, and deploy Railway (`dalembert-server`).

## 交付验收清单
- [x] `token_usage` 遥测提取、`:token_usage` 事件透传（`HubExtension` `"token_usage"` `stream_event`）及 `[TOKEN_USAGE] {...}` 阶段/全局汇总日志落地
- [x] `StageGuardrailState` 与 4 项 Layer 3 动态护栏（`EDIT_THRASH_STEPBACK`、`SIBLING_REGRESSION_GATE`、`ZERO_EDIT_WATCHDOG` / `POLICY_AND_ANTI_ARCHAEOLOGY`、`CONVERGE_AND_SUBMIT`）及 `guardrails` A/B 开关实现
- [x] `swe_bench_workflow_spec.rb` 与 `hub_session_swe_bench_spec.rb` 新增完整 RSpec 单元测试并清理草稿/备份文件
- [x] 更新知识库 `kb/layer3_telemetry_and_guardrails.md`，提交并推送至 `origin/main` 触发 Railway 部署

## 验证结论
- **质量验收**：合并后在 `/Users/kael/workbench/ruby_lab/Dalembert` 执行全量测试 `bundle exec rspec` → **`120 examples, 0 failures`**（耗时 `0.1074s`，exit code `0`）。
- **交付轨迹**：
  - Commit SHA: `8eedd41` (`feat: implement token telemetry and Layer 3 runtime guardrails`, 4 files changed, 1513 insertions, 26 deletions)
  - Push Target: `https://github.com/catclever/Dalembert.git` (`04ec92a..8eedd41 main -> main`)
  - Deployment: Railway `humorous-courage / production` deployment `8411719137` 已触发（`in_progress`）。
