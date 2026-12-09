---
title: Layer 2 Curated Behavioral Stress-Probe Suites & Token Telemetry
description: Active specification for duhem/probes/ (v1_stress_12 12-task probe manifest, registry/filter API, duhem-probes CLI, modal_batch --probe-suite integration) and optional [TOKEN_USAGE] telemetry parsing in duhem/forensics/.
date: '2026-12-09'
---

# Layer 2: Curated Behavioral Stress-Probe Suites (`duhem/probes/`)

## 1. Design Goal
- Provide fast, high-signal 12-task A/B stress suites (`v1_stress_12`) derived from 48-task DeepSeek + HY4 v3 behavioral failure modes so Dalembert/EnginEdge changes can be regression-tested without running full 48-task batches.
- Strictly Python 3.9+ stdlib offline operation (`$0.00` local unit tests and CLI comparison).

## 2. `v1_stress_12` Manifest (`duhem/probes/manifests/v1_stress_12.json`)
| Category | Count | Instance IDs | Target Behavioral Mode |
| :--- | ---: | :--- | :--- |
| `regression_trap` | 4 | `django__django-13028`, `pylint-dev__pylint-6528`, `pylint-dev__pylint-7277`, `pytest-dev__pytest-7521` | F2P=100% fixed (`f2p_100pct_fixed`), P2P regressed (`P6`) |
| `edit_oscillation_and_deadline` | 3 | `mwaskom__seaborn-3069`, `pytest-dev__pytest-6197`, `django__django-13033` | Edit oscillation (`P2`) and agent deadline timeouts with non-empty patch |
| `archaeology_or_stall` | 2 | `sphinx-doc__sphinx-9258`, `sympy__sympy-12481` | Git archaeology probes (`P3`) + zero-edit `720s` stalls (`P1`) |
| `reasoning_control_miss` | 2 | `astropy__astropy-13236`, `mwaskom__seaborn-3187` | Clean 3-phase verified `CORE_REASONING_MISS` controls |
| `clean_pass_canary` | 1 | `django__django-11951` | Clean baseline passing canary (`RESOLVED clean_pass`) |

## 3. Package & CLI Entrypoints
- **Registry API (`duhem/probes/registry.py`, exported via `duhem/probes/__init__.py`)**:
  - `ProbeCase`, `ProbeSuite`
  - `list_probe_suites()`, `load_probe_suite(name="v1_stress_12")`, `filter_probes_by_category(...)`, `get_probe_instance_ids(...)`, `get_probe_category_map(...)`
- **CLI (`duhem-probes` -> `duhem.probes.cli:main`)**:
  - `duhem-probes list [--suite v1_stress_12] [--category ...] [--json]`
  - `duhem-probes run-cmd [--suite v1_stress_12] [--model ...] [--profile ...] [--batch-name ...]`
  - `duhem-probes compare <dir1> <dir2> ... [--suite v1_stress_12] [--out <md>] [--out-json <json>]`
- **Batch Runner Integration (`duhem/swe_bench/modal_batch.py`)**:
  - `--probe-suite <name>` and `--probe-category <cat1,cat2>` automatically resolve probe IDs without manual `--instance-file` and preserve all 12 tasks unless `--limit` is explicitly overridden.
- **Forensics Category Grouping (`duhem/forensics/reporter.py` & `cli.py`)**:
  - `analyze_cohort(..., probe_suite=...)` / `compare_cohorts(..., probe_suite=...)` and `--probe-suite` on `duhem-forensics analyze|compare` populate `CohortReport.probe_categories` and render `## Probe Suite Breakdown (<suite>)`.

## 4. Optional `[TOKEN_USAGE]` Telemetry Parsing (`duhem/forensics/`)
- `trace_parser.parse_token_usage(stdout_lines, stderr_lines)` parses optional `[TOKEN_USAGE]` JSON lines (and `"type"/"event": "token_usage"` or nested `"usage"` payloads, supporting `prompt_tokens`/`input_tokens`, `completion_tokens`/`output_tokens`, and `total_tokens`), summing across all occurrences.
- Legacy traces without `[TOKEN_USAGE]` lines gracefully yield `None` for `prompt_tokens`, `completion_tokens`, and `total_tokens`, and legacy Markdown reports omit token columns cleanly.
- When present, `CohortReport.token_usage` aggregates `instances_with_tokens`, `prompt_tokens`, `completion_tokens`, `total_tokens`, and `avg_total_tokens` across single-cohort, cross-cohort comparison, and instance inspection reports.
