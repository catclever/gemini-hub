---
title: SWE-bench Verified v3 Baseline Findings (2026-11)
description: Verified v3 SWE-bench baseline scores (DeepSeek-V4.1-Flash 75.0% 9/12
  & 70.8% 17/24 vs HY4 41.7% 5/12) and behavioral pathology distribution (Git Archaeology
  + Zero-Edit Paralysis vs Patch Oscillation) stored in Duhem reports/2026-11_swe_bench_verified_v3_baseline.md.
date: '2026-12-09'
---

# SWE-bench Verified v3 Baseline Findings (2026-11)

## 1. Benchmark Summary (`--stratified --seed 42`, `profile=default`, `max_turns=120`, `agent_timeout=720s`)
- **`deepseek-v4.1-flash` (12-Repo Stratified, `swe_verified_12repos_ds_s42`)**: **`9 / 12` (`75.0%`)** strict (`9 / 11 = 81.8%` valid-sample excluding `psf__requests-1766` upstream `SWE-bench#701`). Total elapsed `3984.88s` (`332.1s`/task), `433` tool calls, `32` edits, `0` git-archaeology hits.
- **`deepseek-v4.1-flash` (24-Task Stratified, `swe_verified_24tasks_ds_s42`)**: **`17 / 24` (`70.8%`)** strict (`17 / 23 = 73.9%` valid-sample, `18 / 24` Gold-equivalent). `psf__requests-5414` passes `1/1 F2P` + `130/130 P2P` (`131/131`) under `eval_block_network=False`.
- **`hy4` (12-Repo Stratified v3, `swe_verified_12repos_hy4_s42_v3`)**: **`5 / 12` (`41.7%`)** vs v1/v2 `0/12`. **`5 / 5` (`100%`)** when emitting a non-empty patch (`astropy-8872`, `django-11951`, `flask-5014`, `xarray-4629`, `scikit-learn-14053`); all `7` failures had `0` edits (`0B` patch) and `720s` timeout. Total elapsed `7545.63s` (`628.8s`/task, `1.89x` `ds`), `624` tool calls (`1.44x`), `1,804,259` stderr chars (`1.92x`), **`122` git-archaeology attempts across `8/12` tasks** (all blocked by `normalize_solver_git_baseline` + EnginEdge `eval` policy).

## 2. Diagnostic Implications for `duhem/forensics/` & `duhem/probes/`
- Canonical public report lives in `reports/2026-11_swe_bench_verified_v3_baseline.md` inside `catclever/Duhem`.
- Two complementary pathology families emerged cleanly for Layer 1 classifiers & Layer 3 `Dalembert` guardrails:
  1. **Git Archaeology + Zero-Edit Paralysis** (`hy4`: 8/12 tasks probing `.git`, 7/12 freezing with 0 edits until timeout).
  2. **Patch Oscillation / Regression Thrashing** (`ds` on `pylint-dev__pylint-6528`: 10 edits over `739.22s`).
