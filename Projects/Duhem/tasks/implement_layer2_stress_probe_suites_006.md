---
id: implement_layer2_stress_probe_suites_006
title: Implement Layer 2 Stress-Probe Suites (v1_stress_12) & Token Telemetry Parsing
status: completed
priority: high
tags:
- layer2
- probes
- forensics
- telemetry
session: conversation://v1/default/jetski_remote_agents_3p_devbox/a3dc1c22-5c8b-40b7-a464-a279c99e40d8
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
- `duhem/probes/manifests/v1_stress_12.json` & `duhem/probes/registry.py`: 固化 12 题、5 大分类清单与 `ProbeCase` / `ProbeSuite` 数据模型，提供 `list_probe_suites()`、`load_probe_suite()`、`filter_probes_by_category()`、`get_probe_instance_ids()`、`get_probe_category_map()`，并在 `pyproject.toml` 注册 `duhem-probes` 脚本入口与 `manifests/*.json` package-data。
- `duhem/probes/cli.py`: 实现 `list`、`run-cmd`、`compare` 子命令（支持 `--suite`、`--category`、`--json`、`--out`）。
- `duhem/swe_bench/modal_batch.py`: `select_instances` 与 CLI 接入 `--probe-suite` / `--probe-category`，当指定 `--probe-suite` 且未显式传入 `--limit` 时保留全部 12 题（同时维持默认 `parse_args([]).limit == 10` 向后兼容），并在 `batch_summary.json` / `REPORT.md` / dry-run 表中记录套件信息。
- `duhem/forensics/{schemas,trace_parser,classifiers,reporter,cli}.py`: 新增 `parse_token_usage()` 解析 `[TOKEN_USAGE]` JSON 行（旧日志优雅降级 `None`）；`analyze_cohort` / `compare_cohorts` 与 `duhem-forensics` CLI 支持 `--probe-suite` 按探针分类聚合通过率，并在存在 token 数据时渲染汇总与对比列。

## 交付验收清单
- [x] `duhem/probes/`（`v1_stress_12.json`、`registry.py`、`cli.py`）与 `pyproject.toml` 入口配置
- [x] `modal_batch.py` 集成 `--probe-suite` 与 `--probe-category`
- [x] `duhem/forensics/` 接入 `[TOKEN_USAGE]` 解析与按探针分类聚合报告
- [x] `tests/test_probes.py` 全量单测通过并沉淀 `kb/layer2_probes_spec.md`

## 验证结论
- **质量与单测验收**：
  - `python3 -m unittest discover -s tests -v`（由 `dev` 子代理于交付代码定版后执行）：**Ran 66 tests in 0.676s — OK**（0 failures，覆盖 `test_eval_specs_and_batch.py`、`test_forensics.py` 与新增 `test_probes.py` 8 项回归）。
  - `python3 -m duhem.probes.cli list` 与 `python3 -m duhem.probes.cli run-cmd` 现场输出 12/12 探针与 5 类计数（4/3/2/2/1）及 PVE `--probe-suite v1_stress_12` 命令。
- **交付轨迹**：
  - `catclever/Duhem` `main` 已提交并推送至 `e01f8b4`；`catclever/gemini-hub` `kb/layer2_probes_spec.md`、`kb/knowledge.md` 与任务卡 `#006` 同步推送。
