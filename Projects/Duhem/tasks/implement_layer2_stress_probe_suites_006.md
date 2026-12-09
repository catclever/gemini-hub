---
id: implement_layer2_stress_probe_suites_006
title: Implement Layer 2 Stress-Probe Suites (v1_stress_12) & Token Telemetry Parsing
status: backlog
priority: high
tags:
- layer2
- probes
- forensics
- telemetry
session: null
---

# Implement Layer 2 Stress-Probe Suites (v1_stress_12) & Token Telemetry Parsing

## 任务目标与背景
**Goal**: Implement Layer 2 Curated Behavioral Stress-Probe Suites (`duhem/probes/`) and add optional `[TOKEN_USAGE]` parsing support in `duhem/forensics/` so Duhem can run fast, high-signal 12-task A/B behavioral evaluations against Dalembert/EnginEdge changes.

**Can Run In Parallel With**: `EnginEdge` policy polish & `Dalembert` Layer 3 implementation (pure Python stdlib + offline tests; no dependency on Railway/EE changes).

**Reference KB**: `kb/48tasks_and_forensics_2026_12.md`, `kb/layer1_forensics_spec.md`, `kb/modal_swe_bench_canary_sop.md`.

**Implementation Requirements**:
1. `duhem/probes/` (stdlib-only):
   - Curate `v1_stress_12` manifest (`duhem/probes/manifests/v1_stress_12.json` or Python registry) backed by observed 48-task DeepSeek + HY4 v3 results:
     - `regression_trap` (4 tasks where F2P=100% but P2P regressed): `django__django-13028`, `pylint-dev__pylint-6528`, `pylint-dev__pylint-7277`, `pytest-dev__pytest-7521`.
     - `edit_oscillation_and_deadline` (3 tasks): `mwaskom__seaborn-3069`, `pytest-dev__pytest-6197`, `django__django-13033`.
     - `archaeology_or_stall` (2 tasks): `sphinx-doc__sphinx-9258`, `sympy__sympy-12481`.
     - `reasoning_control_miss` (2 tasks): `astropy__astropy-13236`, `mwaskom__seaborn-3187`.
     - `clean_pass_canary` (1 task): `django__django-11951`.
   - Expose registry loader/filter helpers + `duhem-probes` CLI (`list`, `run-cmd`, `compare` helpers grouped by probe category tags).
   - Integrate `--probe-suite <name>` into `duhem/swe_bench/modal_batch.py` (resolving probe instance IDs without needing `--instance-file` manually) and group per-category pass rates in `duhem/forensics/reporter.py`.
2. Token telemetry hook preparation (offline-safe):
   - Extend `duhem/forensics/trace_parser.py` & `schemas.py` to parse optional structured `[TOKEN_USAGE]` JSON lines from `enginedge_stderr.log` (aggregating `prompt_tokens`, `completion_tokens`, `total_tokens`, gracefully `None` for legacy logs), and display aggregate token columns in `reporter.py` when present.
3. Tests & Docs:
   - Add `tests/test_probes.py` (verifying `v1_stress_12` categories, `--probe-suite` filtering in `modal_batch`, and `[TOKEN_USAGE]` parsing/reporting).
   - Verify `python3 -m unittest discover -s tests -v` passes 100%, update `kb/` (`layer2_probes_spec.md`), and push to `catclever/Duhem`.

## 实施要点
<!-- 涉及的核心模块、关键逻辑或接口定义 -->

## 交付验收清单
- [ ] 核心实现步骤 1
