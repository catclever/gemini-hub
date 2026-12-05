---
title: Layer 1 Offline Trajectory Forensics & 6 Behavioral Pathology Classifiers
description: Active specification for duhem/forensics/ (Duhem Attribution Funnel, Infra Fault Gate, 6 Behavioral Pathology Classifiers P1-P6, causal primary attribution ranking, stdlib-only modules, and duhem-forensics CLI).
date: '2026-12-04'
---

# Layer 1: Offline Trajectory Forensics (`duhem/forensics/`)

## 1. Core Design Principles
- **Stdlib-First Offline Execution**: All modules under `duhem/forensics/` MUST rely strictly on Python 3.9+ standard library (`dataclasses`, `json`, `re`, `pathlib`, `argparse`, `collections`) with zero `modal` or `pyarrow` runtime requirements (`$0.00` offline execution).
- **Duhem Attribution Funnel (`AttributionVerdict`)**:
  1. `RESOLVED`: `eval_summary.resolved == True` (sub-tagged `clean_pass` vs `timeout_salvaged_pass` when `solver_rc == 124`).
  2. `INFRA_FAULT`: Non-behavioral transport, binary, or sandbox infrastructure faults (WebSocket disconnect / HTTP 401/5xx, `BinaryCompatibilityError`, Modal image/exec errors, or clean evaluation `eval_error` / timeout `exit_code == 124`). Excluded from model/behavioral failure attribution.
  3. `AUXILIARY_PATHOLOGY`: One or more of classifiers `P1`–`P6` matched.
  4. `CORE_REASONING_MISS`: Clean `:locate -> :reproduce -> :patch_and_verify` execution, valid production patch, zero harness/verification pathology, yet `FAIL_TO_PASS` still fails.

## 2. The 6 Behavioral Pathology Classifiers (`P1`–`P6`)
| ID | Slug | Primary Causal Precedence | Observable Signals |
| :--- | :--- | :--- | :--- |
| `P3` | `tool_policy_or_mask_friction` | 1 (Earliest causal trigger) | Policy Engine rejections (`weight > 75`, forbidden command/metachar), Anti-Leak path rejections, Stage-1/2 write tool mask hits, or `cloud_osint_count > 0`. |
| `P2` | `action_observation_loop` | 2 | Repeated identical/near-identical tool calls (`>= 3` consecutive or `>= 5` in sliding window) or edit-revert oscillation without progress. |
| `P4` | `edit_and_ast_malformation` | 3 | `replace_symbol` / `edit_file` failures, `SyntaxError`/`IndentationError` in logs or eval output, empty diff after write attempts, or `git apply` / `patch` hunk failures during clean eval. |
| `P1` | `phase_funnel_stall` | 4 | Never enters `patch_and_verify`, or enters late (`> 75%` turns/time) yielding `patch_bytes == 0` or `solver_rc == 124` timeout. |
| `P5` | `verification_blindness` | 5 | Enters `patch_and_verify` and exits `solver_rc == 0` with a patch, but skips test verification or hits internal test-runner env errors (`ImportError`, `DeprecationWarning`, pytest flag mismatch) without resolving them. |
| `P6` | `collateral_regression_overreach` | 6 | `fail_to_pass.failed` & `fail_to_pass.missing` are empty (target bug fixed) while `pass_to_pass.failed` is non-empty, or patch overreaches across unrelated files / leaves stray reproduction scripts. |

## 3. Package Layout & CLI
- Modules: `duhem/forensics/{__init__,schemas,loader,trace_parser,classifiers,reporter,cli}.py`
- Script entrypoint in `pyproject.toml`: `duhem-forensics = "duhem.forensics.cli:main"`
- Subcommands: `analyze <run_dir>`, `compare <dir1> <dir2> ... [--out <path>]`, `inspect <run_dir> --instance-id <iid>`
- Directory compatibility: Supports `runs/batches/<name>/instances/<iid>/summary.json`, legacy cohort layouts (`runs/ds-24/...`, `runs/hy4-v1/...`), and single-task canary layouts (`runs/<iid>/canary_summary.json`).
