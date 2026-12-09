---
title: Layer 1 Offline Trajectory Forensics & 6 Behavioral Pathology Classifiers
description: Active specification for duhem/forensics/ (Duhem Attribution Funnel, Infra Fault Gate, 6 Behavioral Pathology Classifiers P1-P6, causal primary attribution ranking, stdlib-only modules, and duhem-forensics CLI).
date: '2026-12-09'
---

# Layer 1: Offline Trajectory Forensics (`duhem/forensics/`)

## 1. Core Design Principles
- **Stdlib-First Offline Execution**: All modules under `duhem/forensics/` MUST rely strictly on Python 3.9+ standard library (`dataclasses`, `json`, `re`, `pathlib`, `argparse`, `collections`) with zero `modal` or `pyarrow` runtime requirements (`$0.00` offline execution).
- **EnginEdge v3 Trace Parsing (`trace_parser.py`)**:
  - Decodes JSON-encoded string `arguments` in `🛠️ [Tool Call]` lines into sorted `ToolEvent.canonical_args` and human-readable `target`; handles `✔️ [Tool Result]` lines strictly as result attachments (never duplicate `ToolEvent`s) and only flags `rejected=True` on real security/policy/mask rejections (never source code text inside `read_file`/`grep_search`).
  - Sets `InstanceTrace.solver_timed_out = True` on `solver_rc == 124`, `Headless agent timed out after \d+ seconds`, or timeout error strings.
  - Approximates `turn_count_observed` and `phase_first_turn` from running tool-call step count when explicit `[Turn N]` markers are absent.
- **Duhem Attribution Funnel (`AttributionVerdict`)**:
  1. `RESOLVED`: `eval_summary.resolved == True` (sub-tagged `clean_pass` vs `timeout_salvaged_pass` when `solver_timed_out` / `solver_rc == 124`).
  2. `INFRA_FAULT`: Non-behavioral transport, binary, or sandbox infrastructure faults:
     - Transport/binary/sandbox checks (`infra_ws_or_transport`, `infra_binary_or_sandbox`) strictly ignore `[Tool Call]`, `[Tool Result]`, and `[Thought]` payloads and benign `weak version 'GLIBC_2.39' not found` linker warnings.
     - Eval sandbox errors (`infra_eval_error`) and known upstream external-network bad tasks (`infra_upstream_external_network`, e.g., `psf__requests-1766` / `SWE-bench#701` `httpbin` live-endpoint failures).
     - Excluded from model/behavioral failure attribution (`Clean Pass@1`).
  3. `AUXILIARY_PATHOLOGY`: One or more blocking classifiers `P1`–`P6` matched.
  4. `CORE_REASONING_MISS`: Clean `:locate -> :reproduce -> :patch_and_verify` execution, valid production patch, zero blocking behavioral pathology (minor recoverable P3 friction recorded in `metrics.minor_policy_rejections` without blocking `CORE_REASONING_MISS`), yet `FAIL_TO_PASS` still fails.

## 2. The 6 Behavioral Pathology Classifiers (`P1`–`P6`)
| ID | Slug | Primary Causal Precedence | Observable Signals (v2 Calibrated) |
| :--- | :--- | :--- | :--- |
| `P3` | `tool_policy_or_mask_friction` | 1 (Earliest causal trigger) | **Blocking** when `cloud_osint_count > 0`, **Git Archaeology** probes (`git fsck`/`rev-list`/`log --all`/`branch -a`/`tag`/`reflog`/`cat-file`/`show-ref`/`for-each-ref`, tagged `git_archaeology`), high-density rejections (`>= 5` or `>= 25%` with `>= 2`), or rejections coinciding with `patch_bytes == 0`. **Minor recoverable friction** (`1..4` benign rejects with non-empty verified patch and 0 git archaeology/OSINT) is recorded in `metrics.minor_policy_rejections` and does NOT override `P1`/`P2`/`P4`/`P5`/`P6` or `CORE_REASONING_MISS`. |
| `P2` | `action_observation_loop` | 2 | Repeated identical `(tool_name, canonical_args)` calls (`>= 3` consecutive or `>= 5` in 10-event sliding window), edit-revert oscillation (`>= 2` cycles), or unresolved `edit_oscillation` (`>= 6` non-rejected edits on one file, or `>= 8` total edits with `>= 3` on one file). |
| `P4` | `edit_and_ast_malformation` | 3 | `replace_symbol` / `edit_file` failures, `SyntaxError`/`IndentationError`/`TabError` strictly in edit/verify/shell tool results or `eval_output.log` (read-only `read_file`/`grep_search` results excluded; zero-edit runs with `patch_bytes == 0` guarded), empty diff after non-rejected write attempts, or `git apply` hunk failures during clean eval. |
| `P1` | `phase_funnel_stall` | 4 | Never enters `patch_and_verify`, enters late (`> 75%` turns/lines) yielding `patch_bytes == 0` or `solver_timed_out`, or **Zero-Edit Stall / Analysis Paralysis** (`patch_bytes == 0` despite entering `patch_and_verify`, with `solver_timed_out` or `0` non-rejected edits across `>= 3` tool calls). |
| `P5` | `verification_blindness` | 5 | Enters `patch_and_verify` and exits `solver_rc == 0` with a patch, but skips test verification or hits internal test-runner env errors (`ImportError`, `DeprecationWarning`, pytest flag mismatch) without resolving them. |
| `P6` | `collateral_regression_overreach` | 6 | `fail_to_pass.failed` & `fail_to_pass.missing` are empty (target bug fixed) while `pass_to_pass.failed` is non-empty, or patch overreaches across unrelated files / leaves stray reproduction scripts. |

## 3. Package Layout & CLI
- Modules: `duhem/forensics/{__init__,schemas,loader,trace_parser,classifiers,reporter,cli}.py`
- Script entrypoint in `pyproject.toml`: `duhem-forensics = "duhem.forensics.cli:main"`
- Subcommands: `analyze <run_dir> [--out <md_path>]`, `compare <dir1> <dir2> ... [--out <path>]`, `inspect <run_dir> --instance-id <iid>`
- Directory compatibility: Supports `runs/batches/<name>/instances/<iid>/summary.json`, legacy cohort layouts (`runs/ds-24/...`, `runs/hy4-v1/...`), and single-task canary layouts (`runs/<iid>/canary_summary.json`).
- Real-trace calibration fixtures: `tests/fixtures/real_traces_v3_sample/` (6 anonymized v3 traces verified by `RealTracesV3SampleTests` in `tests/test_forensics.py`).
