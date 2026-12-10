---
id: run_ab_probe_validation_for_layer3_guardrails_007
title: 'Run A/B Probe Validation: Baseline vs Layer 3 Guardrails & Policy Polish'
status: completed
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

## 交付验收清单
- [x] 在 PVE `/root/Projects/Duhem` 拉取 `e01f8b4` 并确认 `modal billing summary` 为 `Billed Cost: $0.00`
- [x] 执行 `v1_stress_12` Treatment 批次（`probe_v1_stress_12_ds_l3_treatment`），12/12 完成且 `INFRA_FAULT=0`
- [x] 修复 `duhem/forensics/trace_parser.py` `workflow`/`stage`/`heartbeat` 作用域去重并在 `tests/test_probes.py` 补测（`67 tests in 0.178s — OK`）
- [x] 归档报告 `reports/2026-12_v1_stress_12_ab_validation.md`、更新 `README.md` 与知识库 `v1_stress_12_ab_validation.md` 并推送至 `catclever/Duhem`

## 验证结论
- **质量验收**：
  - `python -m unittest discover -s tests -v` → **`Ran 67 tests in 0.178s — OK`**。
  - `duhem-probes compare --suite v1_stress_12 runs/batches/swe_verified_48tasks_ds_s42 runs/batches/probe_v1_stress_12_ds_l3_treatment` → **`3/12 (25.0%) -> 5/12 (41.7%)`（`+16.7pp`）**，Token 遥测 **`12/12`（`8,079,518` total / `673,293.2` avg）**，`modal billing summary` → **`Billed Cost: $0.00`**（消耗 `$0.77` starter credits）。
- **交付轨迹**：
  - Commit SHA: `e2cd36a` (`docs,forensics: publish v1_stress_12 A/B validation report & deduplicate token scopes (#007)`)。
