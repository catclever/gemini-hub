---
id: layer1_trajectory_forensics_002
title: Implement Layer 1 Offline Trajectory Forensics & 6 Behavioral Pathology Classifiers
status: completed
priority: high
tags:
- forensics
- taxonomy
- cli
- stdlib
session: conversation://v1/default/jetski_remote_agents_3p_devbox/663807e2-6ba4-48cd-8ca3-adf035cd6c02
---

# Implement Layer 1 Offline Trajectory Forensics & 6 Behavioral Pathology Classifiers

## 任务目标与背景
Design and implement Layer 1 (`duhem/forensics/`) purely on Python 3.9+ standard library so `Duhem` can perform `$0.00` offline autopsies over historical and future `runs/` trajectories (`ds-24`, `hy4-v1/v2/v3`, `canary`, `runs/batches/*`), separating `INFRA_FAULT` and 6 behavioral pathologies (`P1`–`P6`) from `CORE_REASONING_MISS`.

## 实施要点
- `duhem/forensics/schemas.py`: Core dataclasses (`ToolEvent`, `InstanceTrace`, `PathologyHit`, `InstanceAutopsy`, `CohortReport`) and verdict enums/constants.
- `duhem/forensics/loader.py`: Layout-agnostic discovery for `runs/batches/<name>/instances/<iid>/summary.json`, legacy cohort layouts (`runs/ds-24/...`), and single-canary `canary_summary.json`.
- `duhem/forensics/trace_parser.py`: Resilient log & diff parser for `enginedge_stdout.log`, `enginedge_stderr.log`, `model.patch`, and `eval_output.log` (structured JSON lines + regex `[OUT]`/`[ERR]` fallback).
- `duhem/forensics/classifiers.py`: Top-level Infra Gate, classifiers `P1`–`P6`, and causal-precedence Primary Pathology ranker (`P3 -> P2 -> P4 -> P1 -> P5 -> P6`).
- `duhem/forensics/reporter.py` & `cli.py`: Cohort aggregation, cross-cohort comparison matrix, counterfactual low-hanging-fruit summary, and `duhem-forensics` (`analyze`, `compare`, `inspect`) registered in `pyproject.toml`.
- `tests/test_forensics.py`: Comprehensive stdlib `unittest` suite covering all layouts, infra faults, `P1`–`P6`, causal primary ranking, core reasoning miss, counterfactuals, and CLI outputs.

## 交付验收清单
- [x] `duhem/forensics/` modules implemented with zero non-stdlib dependencies
- [x] `duhem-forensics` entrypoint registered in `pyproject.toml`
- [x] `tests/test_forensics.py` passes alongside existing 39 tests (`python3 -m unittest discover -s tests -v`)
- [x] `duhem-forensics` CLI smoke tests (`analyze`, `compare`, `inspect`) verified

## 验证结论
- **全量离线单测**: `python3 -m unittest discover -s tests -v` -> **`Ran 51 tests in 0.315s — OK`**（原 `39` 项 `eval_specs`/`modal_canary`/`modal_batch` + 新增 `12` 项 `tests/test_forensics.py` 全绿，零第三方依赖）。
- **CLI 与导出验证**: `python3 -m duhem.forensics.cli --help`（`exit_code=0`，含 `analyze` / `compare` / `inspect`）、`duhem.forensics` 导出 22 个公开符号正常；端到端合成轨迹冒烟测试验证 `FORENSICS_REPORT.md`、`forensics_summary.json`、`compare` 与 `inspect` 输出正确。
- **交付与同步**: 已提交并推送至 `catclever/Duhem` `origin/main`（提交 **`bc48692`**，`9 files changed, 3410 insertions(+), 4 deletions(-)`）；同步更新集中式元数据（`kb/layer1_forensics_spec.md`、`kb/knowledge.md`、`git_status.md`、`tasks/layer1_trajectory_forensics_002.md`）并推送至 `catclever/gemini-hub`。可在 PVE `/root/Projects/Duhem` 拉取后直接运行 `duhem-forensics` 扫描存量 `runs/`。
