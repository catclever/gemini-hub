---
title: 48-Task DeepSeek Expansion & Calibrated v2 Forensics (2026-12)
description: 48-task stratified DeepSeek-V4.1-Flash SWE-bench Verified results (66.7%
  raw / 68.1% Clean Pass@1, $0.00 billed) and calibrated v2 forensics finding 8/15
  salvage candidates and ds-vs-hy4 P1/P3 separation.
date: '2026-12-09'
---

# 48-Task DeepSeek Expansion & Calibrated v2 Forensics (2026-12)

## 1. Cohort Summary (`swe_verified_48tasks_ds_s42`)
- **Pass@1**: **`32 / 48` (`66.7%`)** raw | **`32 / 47` (`68.1%`)** Clean Pass@1 excluding `INFRA_FAULT` (`psf__requests-1766`, upstream `SWE-bench#701`).
- **Execution & Salvage**: `24 resumed + 24 fresh` (`15/24 = 62.5%` on tasks 25–48), `Batch Elapsed: 5624.67s`, `20117.73s` total per-instance (`419.1s`/task avg). `sympy__sympy-23950` (`6940B`) rescued via `timeout_salvaged_pass`. Modal `Metered Cost: $1.04` (CLI `$1.01`), `Latest Billed Cost: $0.00`.
- **Per-Repo Winners (`100%`)**: `scikit-learn` (`4/4`), `sphinx` (`4/4`), `sympy` (`4/4`), `flask` (`1/1`); `80%`: `astropy` (`4/5`), `matplotlib` (`4/5`), `xarray` (`4/5`).
- **Weakest Repos**: `pylint-dev/pylint` (`0/4`), `mwaskom/seaborn` (`0/2`), `django/django` (`2/5`), `pytest-dev/pytest` (`2/4`).

## 2. Calibrated v2 Layer 1 Forensics Findings
- **4-Bucket Distribution (`48` tasks)**: `RESOLVED=32` (`clean_pass=31, timeout_salvaged_pass=1`), `INFRA_FAULT=1` (`psf__requests-1766`), `AUXILIARY_PATHOLOGY=8` (`6x P3, 2x P2`), `CORE_REASONING_MISS=7`.
- **High-Leverage Salvage Candidates (`8 / 15` non-infra failures = `53.3%`)**:
  - `f2p_100pct_fixed` (`4`): `django__django-13028`, `pylint-dev__pylint-6528`, `pylint-dev__pylint-7277`, `pytest-dev__pytest-7521` (failed only 1–4 `P2P` regression tests).
  - `timeout_with_nonempty_patch` (`5`): `django__django-13033`, `matplotlib__matplotlib-22871`, `mwaskom__seaborn-3069`, `pylint-dev__pylint-6528`, `pytest-dev__pytest-6197`.
- **Calibrated `ds-12` vs `hy4-12` Attribution**: `ds-12` (`Clean Pass@1=81.8%`, `1x P2`, `1x CORE_REASONING_MISS`) vs `hy4-12` (`Clean Pass@1=41.7%`, `7x AUXILIARY_PATHOLOGY`: `7x P3` git archaeology + `7x P1` zero-edit `720s` stalls).
- **Artifact**: `reports/2026-12_swe_bench_verified_48tasks_and_forensics.md` in `catclever/Duhem`.
