---
id: run_ab_probe_validation_for_layer3_guardrails_007
title: 'Run A/B Probe Validation: Baseline vs Layer 3 Guardrails & Policy Polish'
status: active
priority: high
tags:
- ab-test
- layer2
- layer3
- modal
session: conversation://ff1557f6-91c8-450a-a1cb-4e0e3f1d89bb
---

# Run A/B Probe Validation: Baseline vs Layer 3 Guardrails & Policy Polish

## 任务目标与背景
**Goal**: Run controlled A/B behavioral validation on PVE Modal Cloud comparing Baseline (`v3`) vs Layer 3 Guardrails + Eval Policy Polish (`Dalembert` + `EnginEdge`) using Duhem's `v1_stress_12` probe suite (`$0.00` Billed Cost).

**Dependencies (Must Complete First)**:
1. `Duhem`: `implement_layer2_stress_probe_suites` (Layer 2 `v1_stress_12` suite + `[TOKEN_USAGE]` parser).
2. `EnginEdge`: `polish_eval_policy_guidance_and_workspace_cd` (PVE `enginedge` rebuilt).
3. `Dalembert`: `implement_token_telemetry_and_runtime_guardrails` (deployed to Railway with `guardrails` toggle + `[TOKEN_USAGE]`).

**Execution Steps (PVE `/root/Projects/Duhem`)**:
1. Pull latest `Duhem` `main` onto PVE and verify `modal billing summary` shows `Billed Cost: $0.00`.
2. Assemble Baseline `v1_stress_12` cohort cleanly from cached `swe_verified_48tasks_ds_s42` / `hy4_v3` runs (`duhem-forensics analyze`), then run Treatment `v1_stress_12` cohort against updated Railway `Dalembert` + rebuilt PVE `EnginEdge` (`--probe-suite v1_stress_12 --model deepseek-v4.1-flash --max-budget-usd 2.5`), plus optional `hy4`/smoke probe check if free.
3. Run `duhem-forensics compare <baseline_probe_dir> <treatment_probe_dir>` to measure:
   - Pass@1 & Clean Pass@1 delta on the 12 stress probes (especially the 4 regression traps & 3 oscillation/deadline traps).
   - Behavioral pathology shift (`P1`–`P6`) and counterfactual conversion rate.
   - Real `token_usage` (`prompt_tokens` / `completion_tokens` / `total_tokens`) cost vs gain tradeoff.
4. Verify `Billed Cost == $0.00`, publish A/B empirical report under `reports/`, update `README.md` & `kb/`, and push to `catclever/Duhem`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
