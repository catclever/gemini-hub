---
id: run_layer1_forensics_on_existing_cohorts_004
title: Run & Calibrate Layer 1 Forensics on Existing DeepSeek & HY4 Cohorts
status: backlog
priority: high
tags:
- forensics
- layer1
- offline
- pve
session: null
---

# Run & Calibrate Layer 1 Forensics on Existing DeepSeek & HY4 Cohorts

## 任务目标与背景
**Goal**: Run Duhem Layer 1 offline trajectory forensics (`duhem-forensics`) over the existing saved v3 cohorts on PVE (`$0.00` LLM/Modal cost) to audit real `P1`–`P6` classification fidelity and calibrate any classifier edge cases.

**Context & Parallel Isolation**:
- Runs independently of the 48-task DeepSeek batch expansion; reads existing immutable cohorts under `/root/Projects/Duhem/runs/batches/`.
- Reference KB: `kb/layer1_forensics_spec.md`, `kb/baseline_findings_2026_11.md`, `kb/playbook.md`.
- Main code files: `duhem/forensics/{classifiers,trace_parser,reporter,cli}.py`, `tests/test_forensics.py`.

**Execution Steps (PVE `/root/Projects/Duhem`)**:
1. Run `.venv/bin/duhem-forensics analyze` on `runs/batches/swe_verified_24tasks_ds_s42`, `runs/batches/swe_verified_12repos_ds_s42`, and `runs/batches/swe_verified_12repos_hy4_s42_v3`.
2. Run `.venv/bin/duhem-forensics compare runs/batches/swe_verified_12repos_ds_s42 runs/batches/swe_verified_12repos_hy4_s42_v3 --out /tmp/ds_vs_hy4_forensics.md`.
3. Audit classification accuracy on known diagnostic cases:
   - `hy4` 8/12 Git archaeology attempts (122 hits) & 7 zero-edit timeouts (`P3` / `P1`).
   - `ds` `pylint-dev__pylint-6528` 10-edit loop (`P2`), plus all other `ds` failures (`seaborn-3187`, `seaborn-3069`, `pylint-4970`, `pytest-6197`, `astropy-13236`, `psf__requests-1766`).
   - Verify whether `psf__requests-1766` (`SWE-bench#701` external network failure) is cleanly separated or needs classifier refinement.
4. Fix any false positives/negatives in `duhem/forensics/` with stdlib unit tests in `tests/test_forensics.py`, re-verify `python3 -m unittest discover -s tests -v`, publish curated forensics findings under `reports/`, and push to `origin/main`.

**Acceptance Criteria**:
- Real-cohort `FORENSICS_REPORT.md` & cross-model comparison generated with `0` runtime crashes.
- Calibrated classifier changes (if any) backed by passing `tests/test_forensics.py` unit tests and a concise `reports/` summary.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
