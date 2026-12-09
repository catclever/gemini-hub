---
title: Layer 3 Token Telemetry & Dynamic Runtime Guardrails
description: Architecture and thresholds for Dalembert SweBenchWorkflow Layer 3 [TOKEN_USAGE]
  telemetry and 4 toggleable dynamic runtime guardrails.
date: '2026-12-09'
---

# Layer 3 Token Telemetry & Dynamic Runtime Guardrails (`SweBenchWorkflow`)

## 1. Structured `token_usage` Telemetry
- `SweBenchWorkflow#run_stage_with_tracking` intercepts `@llm.call_with_system` and extracts `prompt_tokens`, `completion_tokens`, and `total_tokens` from `response.usage` (`OpenStruct`/`Struct`/Hash with `prompt_tokens`/`input_tokens` and `completion_tokens`/`output_tokens`), degrading safely when absent.
- Accumulates per-stage and workflow-total token counts (`last_token_usage`), emits `:token_usage` events (`1-arg` `EventEmitter` contract forwarded by `HubExtension::SessionPatch#wire_agent_event_streams`), and emits parseable `[TOKEN_USAGE] {...}` lines via `:thought` so `EnginEdge` stderr logs capture exact usage metrics even when guardrails are disabled.

## 2. Configurable Dynamic Guardrails (`guardrails: true` default)
- Toggleable via explicit `guardrails:` kwarg, `init` payload `guardrails`, or `ENV["DALEMBERT_GUARDRAILS"]` (`"false"`/`"0"`/`"off"`/`"no"`/`"disabled"` disables guardrails while preserving `[TOKEN_USAGE]` telemetry).
- **`StageGuardrailState`** hooks into `tool_call_start`, `tool_call_end`, and per-turn `call_with_system(system_prompt:, tools:)`:
  1. **Anti-Oscillation (`EDIT_THRASH_STEPBACK`)**: Counts validated `:write_local` edits per normalized file path; on reaching `4` edits (`edit_thrash_threshold`), masks `:write_local` schemas from `tools:` for 1 cooldown turn and injects `[RUNTIME GUARDRAIL: EDIT_THRASH_STEPBACK]` into `system_prompt`.
  2. **Sibling Regression Gate (`SIBLING_REGRESSION_GATE`)**: Checks whether a repo test runner executed after the latest Stage 3 edit; if not and remaining budget `>= 8`, executes at most ONE bounded verification follow-up pass (`<= 12` turns) and preserves prior `patch_report` if the follow-up exhausts turns or errors.
  3. **Zero-Edit Watchdog & Policy/Archaeology Circuit Breaker**: Injects `[RUNTIME GUARDRAIL: ZERO_EDIT_WATCHDOG]` at `>= 12` zero-edit Stage 3 turns (cleared upon first edit) and `[RUNTIME GUARDRAIL: POLICY_AND_ANTI_ARCHAEOLOGY]` at `>= 2` policy rejections or git-archaeology probes.
  4. **Soft-Deadline Convergence (`CONVERGE_AND_SUBMIT`)**: Injects submission convergence directive when Stage 3 has edits and elapsed `>= 540.0s` (or `patch_budget >= 25 && remaining_turns <= 15`).
