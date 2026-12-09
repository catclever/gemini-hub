---
id: run_layer1_forensics_on_existing_cohorts_004
title: Run & Calibrate Layer 1 Forensics on Existing DeepSeek & HY4 Cohorts
status: completed
priority: high
tags:
- forensics
- layer1
- offline
- pve
session: conversation://v1/default/jetski_remote_agents_3p_devbox/a3dc1c22-5c8b-40b7-a464-a279c99e40d8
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
- **2026-12-09 v2 分类器校准（Cloud 已合入 `origin/main`，待 PVE 拉取全量重跑）**：
  1. `trace_parser.py` / `schemas.py`：解析 EnginEdge v3 `[Tool Call]` 的 JSON 字符串 `arguments` 为排序后的 `canonical_args`；正确归并 `[Tool Result]` 避免重复事件与源码误报拒绝；新增 `solver_timed_out`（覆盖 `Headless agent timed out after \d+ seconds`）及基于工具步数的 `turn_count_observed` / `phase_first_turn` 近似。
  2. `INFRA_FAULT`：跳过 `[Tool Call]`/`[Tool Result]`/`[Thought]` 载荷与良性 `weak version GLIBC` 警告（修复 `sphinx-9258` 误判）；新增 `infra_upstream_external_network` 识别 `psf__requests-1766`（`SWE-bench#701` `httpbin` 坏题）。
  3. `P4`：排除 `read_file`/`grep_search` 等只读浏览工具正文，并增加零编辑守卫（修复 `pylint-6528` / `hy4` 零编辑误报）。
  4. `P1`：基于 `solver_timed_out` 增加 Zero-Edit Stall / Analysis Paralysis 覆盖，并同步更新 `timeout_with_nonempty_patch` 与 `timeout_salvaged_pass`。
  5. `P3` & `P2`：`P3` 拆分阻塞性摩擦与可恢复轻度摩擦（`minor_policy_rejections` 不覆盖 `P1`/`P2`/`P4`/`P5`/`P6` 或 `CORE_REASONING_MISS`），新增 `git_archaeology` 显式探针识别；`P2` 改为按 `(tool_name, canonical_args)` 判重并新增 `edit_oscillation` 规则。
  6. 回归验证：`python3 -m unittest discover -s tests -v`（58/58 通过），6 份真实夹具 `tests/fixtures/real_traces_v3_sample` 全量校准通过（`RESOLVED=1, INFRA_FAULT=1, AUXILIARY_PATHOLOGY=3, CORE_REASONING_MISS=1`）。

## 交付验收清单
- [x] PVE 初跑既有队列并提取 6 份真实校准夹具（`tests/fixtures/real_traces_v3_sample/`）
- [x] 完成 5 项分类器偏差校准、58 项 stdlib 回归单测并推送 `origin/main`
- [x] 更新 `kb/layer1_forensics_spec.md` 规范
- [ ] PVE 拉取最新 `main` 重跑全量队列（`ds-24`、`ds-12`、`hy4-v3`）并发布 `reports/` 对比摘要

## 验证结论

- **质量与功能验证**:
  - 依据真实 PVE 轨迹暴露的 5 项偏差，完成 `duhem/forensics/` v2 校准并新增 6 份脱敏一手回归夹具（`tests/fixtures/real_traces_v3_sample/`，`d84ec44`）；离线单测 `python3 -m unittest discover -s tests -v` -> **`Ran 58 tests in 0.187s — OK`**。
  - PVE 同步 `8487df7` 后对全量队列重跑 `.venv/bin/duhem-forensics analyze` & `compare`：
    - `swe_verified_12repos_ds_s42`：`RESOLVED=9, INFRA_FAULT=1 (psf__requests-1766), AUXILIARY_PATHOLOGY=1 (P2), CORE_REASONING_MISS=1`，`Clean Pass@1 = 81.8% (9/11)`；
    - `swe_verified_12repos_hy4_s42_v3`：`RESOLVED=5, INFRA_FAULT=0, AUXILIARY_PATHOLOGY=7 (7x P3 + 7x P1, P4=0)`，消除 `sphinx-9258` 误杀并完整捕获 `hy4` 7 次 Git 考古+零编辑超时；
    - `swe_verified_24tasks_ds_s42`：`RESOLVED=17, INFRA_FAULT=1, AUXILIARY_PATHOLOGY=4, CORE_REASONING_MISS=2`，`Clean Pass@1 = 73.9% (17/23)`。
- **交付与环境流向**:
  - 代码与实测对比报告发布于 `catclever/Duhem`（`d84ec44` -> `8487df7`，含 `reports/2026-12_swe_bench_verified_48tasks_and_forensics.md`），知识库更新 `kb/layer1_forensics_spec.md` 与 `kb/48tasks_and_forensics_2026_12.md`。
