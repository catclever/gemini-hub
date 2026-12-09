---
id: expand_deepseek_stratified_48_tasks_005
title: Expand Stratified DeepSeek-V4.1-Flash SWE-bench Evaluation to 48 Tasks
status: completed
priority: high
tags:
- swe-bench
- deepseek
- modal
- batch
session: null
---

# Expand Stratified DeepSeek-V4.1-Flash SWE-bench Evaluation to 48 Tasks

## 任务目标与背景
**Goal**: Leverage free `deepseek-v4.1-flash` availability and fresh December Modal Starter credits (`$30.00/mo`, currently `$0.00` metered) to expand the stratified SWE-bench Verified sample from 24 to 48 tasks (`12 repos x 4 tasks`, `seed=42`).

**Context & Parallel Isolation**:
- Runs independently of Layer 1 forensics calibration; writes strictly to a new batch directory `runs/batches/swe_verified_48tasks_ds_s42` seeded from the 24 cached instances in `swe_verified_24tasks_ds_s42`.
- Reference KB: `kb/modal_swe_bench_canary_sop.md`, `kb/baseline_findings_2026_11.md`, `kb/playbook.md`.
- Note: Do NOT install or run `modal` on Mac; run on PVE (`/root/Projects/Duhem/.venv/bin/python`) with `BillingCircuitBreaker` enforced (`Billed Cost == $0.00`). Also confirm `catclever/Duhem` origin/main is synced on PVE before launching.

**Execution Steps (PVE `/root/Projects/Duhem`)**:
1. Verify `modal billing summary` shows `$0.00` billed cost, and seed the first 24 cached results cleanly so `--resume` skips them and only executes the 24 new tasks (`25..48`):
   ```bash
   cd /root/Projects/Duhem
   mkdir -p runs/batches/swe_verified_48tasks_ds_s42/instances
   cp -an runs/batches/swe_verified_24tasks_ds_s42/instances/* runs/batches/swe_verified_48tasks_ds_s42/instances/
   PYTHONUNBUFFERED=1 .venv/bin/python -m duhem.swe_bench.modal_batch \
     --batch-name swe_verified_48tasks_ds_s42 \
     --stratified --seed 42 --limit 48 --concurrency 2 \
     --profile default --model deepseek-v4.1-flash \
     --max-budget-usd 4.0
   ```
2. Run `.venv/bin/duhem-forensics analyze runs/batches/swe_verified_48tasks_ds_s42` over the completed 48-task cohort.
3. Verify `/root/.local/bin/modal billing summary` still reports `Billed Cost: $0.00`.
4. Publish the 48-task Pass@1 + failure-pathology report under `reports/`, update `README.md` Baseline Benchmarks table and `kb/`, and push to `origin/main`.

**Acceptance Criteria**:
- `48/48` completed (`24 resumed + 24 fresh`) with `CircuitBreaker: OK` and `Billed Cost: $0.00`.
- Per-repo Pass@1 breakdown and `duhem-forensics` pathology distribution published in `reports/` and committed to `main`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1

## 验证结论

- **质量与功能验证**:
  - `swe_verified_48tasks_ds_s42`（`--stratified --seed 42 --limit 48 --concurrency 2 --profile default --model deepseek-v4.1-flash --max-budget-usd 4.0`）`48/48` 全部完成（`24 resumed + 24 executed`），**Pass@1 = `32 / 48` (`66.7%`)**，剔除 `psf__requests-1766` 后 **Clean Pass@1 = `32 / 47` (`68.1%`)**（含 `sympy__sympy-23950` `timeout_salvaged_pass`）；`Cloud OSINT Violations: 0`；批次耗时 `5624.67s`。
  - 校准版 `duhem-forensics analyze` 结果：`RESOLVED=32, INFRA_FAULT=1, AUXILIARY_PATHOLOGY=8 (6x P3, 2x P2), CORE_REASONING_MISS=7`，识别出 **`8` 道高价值 `salvage_candidate`**（其中 `4` 题 `F2P` 100% 通过仅差 1–4 项 `P2P` 回归）。
- **交付与账单追踪**:
  - 完整报告：`reports/2026-12_swe_bench_verified_48tasks_and_forensics.md` + `README.md` 已推至 `catclever/Duhem`（**`8487df7`**）并同步 PVE `/root/Projects/Duhem`；
  - Modal Billing Circuit Breaker：`OK`，最新 `Metered Cost: $1.01`（REPORT `$1.04`），**`Billed Cost: $0.00`**。
